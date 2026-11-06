# ============================================================
# ALRM_WALKFORWARD.py  (revised audit runner)
# ============================================================
# CONVENTIONS (also printed at run time)
#   * No parameter is fitted. The strategies are fixed rules, so this is ONE backtest cut
#     into yearly windows. BURN_IN_YEARS only skips the first years; results are NOT
#     out-of-sample with respect to how the rules were designed.
#   * Risk-free: file column in CASH_RATE_UNITS ("percent" or "decimal"), read as an
#     ANNUAL effective yield, converted once: daily = (1 + annual)^(1/ppy) - 1.
#   * Annualisation: years = number_of_returns / ppy (ppy = 365 crypto, 252 equities),
#     the same convention as vol and Sharpe.
#   * Execution: "Standard" trades at the close of the signal bar (zero latency);
#     "1Bar_Delay" trades at the next bar's close.
#   * Turnover = sum |traded notional| per year, buys + sells, as a fraction of equity.
#     Cost = cost_bps per unit traded (i.e. per side). Strategies, BH, 60/40 and the
#     exposure-matched benchmarks all go through the SAME engine.
# ============================================================

import os
import zlib
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42

# ============================================================
# CONFIG
# ============================================================
ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_FILES = {
    "SPX": ROOT_DIR / "data" / "raw_spx.csv",
    "NDX": ROOT_DIR / "data" / "raw_ndx.csv",
    "BTC": ROOT_DIR / "data" / "raw_btc.csv",
    "ETH": ROOT_DIR / "data" / "raw_eth.csv",
    "SOL": ROOT_DIR / "data" / "raw_sol.csv",
}
CRYPTO = {"BTC", "ETH", "SOL"}
OUT_DIR = ROOT_DIR / "reports" / "walkforward"

# --- cash rate: explicit and fail-closed (no silent 4% fallback) ---
CASH_RATE_CSV = ROOT_DIR / "data" / "raw" / "us_3m_tbill.csv"
CASH_RATE_UNITS = "percent"                      # "percent": 4.5 = 4.5%   |   "decimal": 0.045
ALLOW_FLAT_RF_FALLBACK = False                   # True = use FLAT_RF if the file is missing (loud warning)
FLAT_RF = 0.04

BURN_IN_YEARS = 0          # fixed rules: WARMUP already covers indicator start-up; a longer burn-in only discards data
WARMUP = 260
COST_BPS_LIST = [15, 30, 50, 100]
PRIMARY_COST_BPS = 15
DRIFT_COSTS = False        # True = also charge for rebalancing weight drift (all strategies/benchmarks)

# --- strategy specs: keep identical to the locked/frozen versions ---
OAC_FLOOR = 0.10           # locked OPTION_AC V1 floor is 10%. (The old runner used 0.25.)
DMA_DEADBAND = 0.05        # matches DMA_STRENGTH rebalance_band. Set 0.0 to reproduce the old runner.

# --- non-inferiority test vs OPTION_AC_V1 ---
PRIMARY_ASSETS = ("BTC", "NDX", "SPX")   # the multiple-comparison family; ETH/SOL are exploratory (too short to power a test)
NI_MARGIN = -0.10          # pass if Sharpe(strategy) - Sharpe(OAC) >= -0.10
ALPHA = 0.05               # one-sided, family-wise (Bonferroni over every comparison)
N_BOOT = 10_000
BLOCK_SIZES = (10, 20, 60)  # most conservative lower bound across block lengths is used

BENCHMARKS = ("BH", "ASSET_60_CASH_40")
REF = "OPTION_AC_V1"


def periods_per_year(asset):
    return 365 if asset.upper() in CRYPTO else 252


# ============================================================
# DATA
# ============================================================
def load_close_clean(path, asset_name):
    if not os.path.exists(path):
        raise FileNotFoundError(f"Data file not found for {asset_name} at: {path}")
    df = pd.read_csv(path)
    cols = {c.lower().strip(): c for c in df.columns}
    dcol = next((cols[k] for k in ("date", "datetime", "timestamp", "time") if k in cols), df.columns[0])
    ccol = next((cols[k] for k in ("close", "adj close", "adj_close", "price", "value") if k in cols), None)
    if ccol is None:
        raise ValueError(f"No price column for {asset_name}. Found: {list(df.columns)}")

    s = pd.Series(pd.to_numeric(df[ccol], errors="coerce").values,
                  index=pd.to_datetime(df[dcol], errors="coerce"))
    s = s[s.index.notna()].dropna()
    if (s <= 0).any():
        print(f"[WARNING] {asset_name}: {(s <= 0).sum()} non-positive prices removed.")
        s = s[s > 0]
    if s.index.duplicated().any():
        print(f"[WARNING] {asset_name}: {s.index.duplicated().sum()} duplicate timestamps, keeping first.")
        s = s[~s.index.duplicated(keep="first")]
    s = s.sort_index()
    stale = (s == s.shift(1)) & (s == s.shift(2)) & (s == s.shift(3)) & (s == s.shift(4)) & (s == s.shift(5))
    if stale.any():
        print(f"[INFO] {asset_name}: {stale.sum()} stale price bars.")
    return s.rename("close")


def rf_series(index):
    """Annual effective risk-free yield (decimal) aligned to `index`."""
    if CASH_RATE_CSV and CASH_RATE_CSV.exists():
        c = pd.read_csv(CASH_RATE_CSV)
        low = {col.lower().strip(): col for col in c.columns}
        dcol = next((low[k] for k in ("date", "observation_date", "datetime") if k in low), c.columns[0])
        rcol = low.get("rate") or next(col for col in c.columns if col != dcol)
        s = pd.Series(pd.to_numeric(c[rcol], errors="coerce").values,
                      index=pd.to_datetime(c[dcol], errors="coerce"))
        s = s[s.index.notna()].dropna()
        s = s[~s.index.duplicated(keep="last")].sort_index()
        if CASH_RATE_UNITS == "percent":
            s = s / 100.0
        elif CASH_RATE_UNITS != "decimal":
            raise ValueError("CASH_RATE_UNITS must be 'percent' or 'decimal'")
        if s.empty or s.min() < -0.01 or s.max() > 0.25:
            raise ValueError(f"Cash rate out of plausible range after unit conversion "
                             f"(min {s.min():.4f}, max {s.max():.4f}). Check CASH_RATE_UNITS.")
        out = s.reindex(index.union(s.index)).ffill().reindex(index)
        lead = int(out.isna().sum())
        if lead:
            print(f"[WARNING] rf: {lead} bars before the first rate observation, back-filled.")
            out = out.bfill()
        if index.max() - s.index.max() > pd.Timedelta(days=60):
            print(f"[WARNING] rf: rate file ends {s.index.max().date()}, price data ends {index.max().date()}.")
        return out
    if ALLOW_FLAT_RF_FALLBACK:
        print(f"[WARNING] Cash-rate file not found ({CASH_RATE_CSV}); using FLAT {FLAT_RF:.2%} for ALL dates.")
        return pd.Series(FLAT_RF, index=index)
    raise FileNotFoundError(f"Cash-rate file not found: {CASH_RATE_CSV}. Set an absolute path, "
                            f"or ALLOW_FLAT_RF_FALLBACK=True to accept a flat {FLAT_RF:.0%}.")


def to_daily(rf_annual, ppy):
    return ((1 + rf_annual) ** (1 / ppy) - 1).fillna(0.0)


# ============================================================
# SIGNALS (unlagged: decided at the close of bar t)
# ============================================================
def apply_deadband(x, band):
    if band <= 0:
        return x
    v = x.to_numpy(float)
    out = np.zeros_like(v)
    cur = np.nan
    for i, val in enumerate(v):
        if np.isnan(val):
            continue
        if np.isnan(cur) or abs(val - cur) >= band:
            cur = val
        out[i] = cur
    return pd.Series(out, index=x.index)


def dma_v1(close, ppy, windows=(50, 75, 150, 200), vol_win=40, target_vol=0.20,
           lower=0.05, upper=0.10, deadband=None):
    deadband = DMA_DEADBAND if deadband is None else deadband
    scores = [((close / close.rolling(w).mean() - 1 + lower) / upper).clip(0, 1) for w in windows]
    trend = pd.concat(
        scores,
        axis=1
    ).mean(
        axis=1,
        skipna=False
    )
    vol = close.pct_change().rolling(vol_win).std() * np.sqrt(ppy)
    expo = (trend * (target_vol / vol).clip(0, 1)).fillna(0)
    return apply_deadband(expo, deadband)


def option_ac_v1(close, ppy, dma_win=200, vol_win=40, target_vol=0.20, floor=None):
    floor = OAC_FLOOR if floor is None else floor
    dma = close.rolling(dma_win).mean()
    vol = close.pct_change().rolling(vol_win).std() * np.sqrt(ppy)
    raw = (target_vol / vol).clip(upper=1)
    exp = np.where(close > dma, np.maximum(floor, raw), floor)
    return pd.Series(exp, index=close.index).fillna(floor)


def blend_dma_oac(close, ppy):
    return (dma_v1(close, ppy) + option_ac_v1(close, ppy)) / 2.0


def build_signals(close, ppy):
    const = lambda w: pd.Series(w, index=close.index)
    return {
        "DMA_V1": dma_v1(close, ppy, lower=0.05, upper=0.10),
        "DMA_V1_W1": dma_v1(close, ppy, lower=0.075, upper=0.15),
        "DMA_V1_W2": dma_v1(close, ppy, lower=0.10, upper=0.20),
        "OPTION_AC_V1": option_ac_v1(close, ppy),
        "BLEND_DMA_OAC": blend_dma_oac(close, ppy),
        "BH": const(1.0),                      # benchmarks go through the same engine
        "ASSET_60_CASH_40": const(0.6),
    }


# ============================================================
# ENGINE (one engine for strategies AND benchmarks)
# ============================================================
def traded_notional(pos, ret, daily_rf):
    if not DRIFT_COSTS:
        return pos.diff().abs().fillna(pos.abs())
    gross = pos * ret + (1 - pos) * daily_rf
    w_post = pos * (1 + ret) / (1 + gross)            # weight at the close, before re-trading
    return (pos - w_post.shift(1)).abs().fillna(pos.abs())


def run_engine(ret, expo, daily_rf, cost_bps, exec_delay):
    pos = expo.shift(exec_delay).fillna(0.0).clip(0, 1)
    trade = traded_notional(pos, ret, daily_rf)
    net = pos * ret + (1 - pos) * daily_rf - trade * cost_bps / 1e4
    return net.iloc[WARMUP:], pos.iloc[WARMUP:], trade.iloc[WARMUP:]


# ============================================================
# METRICS
# ============================================================
def sharpe_excess(r, daily_rf, ppy):
    ex = r - daily_rf.reindex(r.index)
    sd = ex.std()
    return ex.mean() / sd * np.sqrt(ppy) if sd > 0 else np.nan


def longest_underwater_bars(eq):
    uw = eq < eq.cummax()
    if not uw.any():
        return 0
    gid = (uw != uw.shift()).cumsum()
    return int(uw.groupby(gid).sum().max())


def perf(r, pos, trade, daily_rf, ppy):
    n = len(r)
    if n == 0:
        return dict(CAGR=np.nan, Sharpe=np.nan, Vol=np.nan, MaxDD=np.nan, Longest_Underwater_Bars=0,
                    Calmar=np.nan, Turnover=np.nan, AvgExposure=np.nan, TimeInvested=np.nan)
    years = n / ppy
    eq = (1 + r).cumprod()
    cagr = eq.iloc[-1] ** (1 / years) - 1 if eq.iloc[-1] > 0 else -1.0
    maxdd = (eq / eq.cummax() - 1).min()
    return dict(
        CAGR=cagr,
        Sharpe=sharpe_excess(r, daily_rf, ppy),
        Vol=r.std() * np.sqrt(ppy),
        MaxDD=maxdd,
        Longest_Underwater_Bars=longest_underwater_bars(eq),
        Calmar=cagr / abs(maxdd) if maxdd < 0 else np.nan,
        Turnover=trade.sum() / years,
        AvgExposure=pos.mean(),
        TimeInvested=(pos > 0.05).mean(),
    )


def valid_oos_mask(index, first_test_year, min_obs):
    yrs = pd.Series(index.year, index=index)
    counts = yrs.groupby(yrs).size()
    ok = counts[(counts.index >= first_test_year) & (counts >= min_obs)].index
    return np.isin(index.year, ok)


# ============================================================
# BOOTSTRAP: Sharpe difference, paired, vectorised moving blocks
# ============================================================
def boot_sharpe_diff(ex_s, ex_r, ppy, block, n_boot, rng):
    n = len(ex_s)
    if n < 3 * block:
        return None
    nb = -(-n // block)
    offs = np.arange(block)
    out = np.empty(n_boot)
    chunk = max(1, int(4_000_000 // n))
    for lo in range(0, n_boot, chunk):
        m = min(chunk, n_boot - lo)
        starts = rng.integers(0, n - block + 1, size=(m, nb))
        idx = (starts[:, :, None] + offs).reshape(m, -1)[:, :n]
        s, r = ex_s[idx], ex_r[idx]
        out[lo:lo + m] = (s.mean(1) / s.std(1, ddof=1) - r.mean(1) / r.std(1, ddof=1)) * np.sqrt(ppy)
    return out


CONVENTIONS = __doc__.split("# CONVENTIONS", 1)[-1] if __doc__ else ""


# ============================================================
# MAIN
# ============================================================
def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    print("=" * 80)
    print("CONFIG: OAC_FLOOR=%.2f  DMA_DEADBAND=%.2f  DRIFT_COSTS=%s  PRIMARY_COST=%d bps  rf units=%s"
          % (OAC_FLOOR, DMA_DEADBAND, DRIFT_COSTS, PRIMARY_COST_BPS, CASH_RATE_UNITS))
    print("No parameters are fitted: windows are slices of one fixed-rule backtest (burn-in %dy)." % BURN_IN_YEARS)
    print("=" * 80)

    rows, cont, ctx = [], {}, {}

    for asset, path in DATA_FILES.items():
        print(f"\nProcessing {asset}")
        ppy = periods_per_year(asset)
        close = load_close_clean(path, asset)
        rf_ann = rf_series(close.index)
        daily_rf = to_daily(rf_ann, ppy)
        ret = close.pct_change().fillna(0.0)
        sigs = build_signals(close, ppy)
        first_test_year = int(close.index.year.min()) + BURN_IN_YEARS
        min_obs = 50 if ppy == 252 else 70
        print(f"  rows={len(close)}  {close.index[0].date()} -> {close.index[-1].date()}  "
              f"first OOS year={first_test_year}")
        ctx[asset] = dict(ppy=ppy, ret=ret, daily_rf=daily_rf, names=list(sigs),
                          first_test_year=first_test_year, min_obs=min_obs)

        for cost in COST_BPS_LIST:
            for delay, label in ((1, "Standard"), (2, "1Bar_Delay")):
                series = {}
                for name, expo in sigs.items():
                    r, pos, trade = run_engine(ret, expo, daily_rf, cost, delay)
                    keep = valid_oos_mask(r.index, first_test_year, min_obs)
                    series[name] = (r[keep], pos[keep], trade[keep])
                common = None
                for r_, _, _ in series.values():
                    common = r_.index if common is None else common.intersection(r_.index)
                for name, (r, pos, trade) in series.items():
                    r, pos, trade = r.reindex(common), pos.reindex(common), trade.reindex(common)
                    cont[(asset, cost, label, name)] = (r, pos, trade)
                    for y in sorted(set(common.year)):
                        sel = common.year == y
                        rows.append({"Asset": asset, "Strategy": name, "CostBPS": cost, "Execution": label,
                                     "TestYear": y, **perf(r[sel], pos[sel], trade[sel],
                                                           daily_rf, ppy)})

    # ---------------- continuous results, all cost/delay combos ----------------
    cont_rows = []
    for (asset, cost, label, name), (r, pos, trade) in cont.items():
        c = ctx[asset]
        cont_rows.append({"Asset": asset, "Strategy": name, "CostBPS": cost, "Execution": label,
                          "OOS_Bars": len(r), **perf(r, pos, trade, c["daily_rf"], c["ppy"])})
    stress_df = pd.DataFrame(cont_rows)
    stress_df.to_csv(os.path.join(OUT_DIR, "continuous_cost_delay_stress.csv"), index=False)
    pd.DataFrame(rows).to_csv(os.path.join(OUT_DIR, "walkforward_results.csv"), index=False)

    # ---------------- primary table + exposure-matched benchmark ----------------
    prim = stress_df[(stress_df.CostBPS == PRIMARY_COST_BPS) & (stress_df.Execution == "Standard")].copy()
    m_sh, m_dd = [], []
    for _, row in prim.iterrows():
        c = ctx[row.Asset]
        w = float(row.AvgExposure)
        const = pd.Series(w, index=c["ret"].index)
        r, pos, trade = run_engine(c["ret"], const, c["daily_rf"], PRIMARY_COST_BPS, 1)
        idx = cont[(row.Asset, PRIMARY_COST_BPS, "Standard", row.Strategy)][0].index
        mm = perf(r.reindex(idx), pos.reindex(idx), trade.reindex(idx), c["daily_rf"], c["ppy"])
        m_sh.append(mm["Sharpe"])
        m_dd.append(mm["MaxDD"])
    prim["Matched_BH_Sharpe"], prim["Matched_BH_MaxDD"] = m_sh, m_dd
    prim["dSharpe_vs_matched"] = prim["Sharpe"] - prim["Matched_BH_Sharpe"]
    prim["dMaxDD_vs_matched"] = prim["MaxDD"] - prim["Matched_BH_MaxDD"]     # > 0 = shallower
    prim = prim.sort_values(["Asset", "Sharpe"], ascending=[True, False])
    prim.to_csv(os.path.join(OUT_DIR, "continuous_oos_performance.csv"), index=False)

    # ---------------- pre-registered rule: aligned point estimate + bootstrap ----------------
    pairs = [(a, n) for a in DATA_FILES for n in ctx[a]["names"] if n != REF and n not in BENCHMARKS]
    m_fam = sum(1 for a, _ in pairs if a in PRIMARY_ASSETS)
    rule_rows = []
    for asset, name in pairs:
        c = ctx[asset]
        ppy = c["ppy"]
        r_s = cont[(asset, PRIMARY_COST_BPS, "Standard", name)][0]
        r_o = cont[(asset, PRIMARY_COST_BPS, "Standard", REF)][0]
        idx = r_s.index.intersection(r_o.index)                       # ONE aligned sample for everything
        r_s, r_o = r_s.reindex(idx), r_o.reindex(idx)
        rf_a = c["daily_rf"].reindex(idx)
        s_s, s_o = sharpe_excess(r_s, rf_a, ppy), sharpe_excess(r_o, rf_a, ppy)
        delta = s_s - s_o

        tab_s = prim[(prim.Asset == asset) & (prim.Strategy == name)].Sharpe.iloc[0]
        tab_o = prim[(prim.Asset == asset) & (prim.Strategy == REF)].Sharpe.iloc[0]
        assert abs(delta - (tab_s - tab_o)) < 1e-9, "point estimate differs from continuous table"

        ex_s, ex_r = (r_s - rf_a).to_numpy(), (r_o - rf_a).to_numpy()
        lb_unadj, lb_adj = [], []
        for block in BLOCK_SIZES:
            rng = np.random.default_rng(zlib.crc32(f"{SEED}|{asset}|{name}|{block}".encode()))
            d = boot_sharpe_diff(ex_s, ex_r, ppy, block, N_BOOT, rng)
            if d is None:
                continue
            lb_unadj.append(np.percentile(d, 100 * ALPHA))
            lb_adj.append(np.percentile(d, 100 * ALPHA / m_fam))
        lb_u = min(lb_unadj) if lb_unadj else np.nan
        lb_a = min(lb_adj) if lb_adj else np.nan

        cal_s = prim[(prim.Asset == asset) & (prim.Strategy == name)].Calmar.iloc[0]
        cal_o = prim[(prim.Asset == asset) & (prim.Strategy == REF)].Calmar.iloc[0]
        rule_rows.append({
            "Asset": asset, "Strategy": name, "Family": "primary" if asset in PRIMARY_ASSETS else "exploratory", "OOS_Bars": len(idx),
            "Strategy_Sharpe": s_s, "OAC_Sharpe": s_o, "Delta_Sharpe": delta, "Delta_Calmar": cal_s - cal_o,
            "LB_95_unadj": lb_u, f"LB_bonf_m{m_fam}": lb_a,
            "Point_Rule_Pass": bool(delta >= NI_MARGIN),
            "NonInferior_Proven": bool(pd.notna(lb_a) and lb_a > NI_MARGIN),
            "Superior_Proven": bool(pd.notna(lb_a) and lb_a > 0),
        })
    rule_df = pd.DataFrame(rule_rows)
    rule_df.to_csv(os.path.join(OUT_DIR, "pre_registered_rule_evaluation.csv"), index=False)

    # ---------------- print ----------------
    cols = ["Asset", "Strategy", "OOS_Bars", "CAGR", "Sharpe", "Vol", "MaxDD", "Longest_Underwater_Bars",
            "Calmar", "AvgExposure", "Turnover", "Matched_BH_Sharpe", "dSharpe_vs_matched", "dMaxDD_vs_matched"]
    print("\n" + "=" * 80 + f"\nPRIMARY: CONTINUOUS OOS @ {PRIMARY_COST_BPS} bps, Standard (excess-return Sharpe)\n" + "=" * 80)
    print(prim[cols].round(4).to_string(index=False))

    piv = stress_df.pivot_table(index=["Asset", "Strategy"], columns=["CostBPS", "Execution"], values="Sharpe")
    print("\n" + "=" * 80 + "\nCONTINUOUS SHARPE UNDER COST / DELAY STRESS\n" + "=" * 80)
    print(piv.round(3).to_string())

    print("\n" + "=" * 80 +
          f"\nNON-INFERIORITY VS {REF}  (margin {NI_MARGIN}, one-sided alpha {ALPHA}, Bonferroni over {m_fam} primary comparisons)\n"
          + "=" * 80)
    print(rule_df.round(4).to_string(index=False))
    print("\nNOTE: 'Point_Rule_Pass' is a screening rule. 'NonInferior_Proven' needs the adjusted lower bound > margin;"
          " inconclusive (False) is the usual outcome with short samples. 'exploratory' rows use the same adjusted bound but are not part of the pre-registered family.")
    print(f"\nSaved reports to {OUT_DIR}")


if __name__ == "__main__":
    main()
