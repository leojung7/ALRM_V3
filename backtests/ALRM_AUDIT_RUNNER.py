# ============================================================
# ALRM_AUDIT_RUNNER.py (Fully Repaired & Multi-Cost Grid Export)
# ============================================================
import argparse
import os
import warnings
from functools import lru_cache

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore", category=RuntimeWarning)

# ============================================================
# CONFIG  (edit once, BEFORE looking at results)
# ============================================================
DATA_FILES = {
    "BTC": r"C:\Model\ALRM_V2_GITHUB\data\raw_btc.csv",
    "ETH": r"C:\Model\ALRM_V2_GITHUB\data\raw_eth.csv",
    "SOL": r"C:\Model\ALRM_V2_GITHUB\data\raw_sol.csv",
    "NDX": r"C:\Model\ALRM_V2_GITHUB\data\raw_ndx.csv",
    "SPX": r"C:\Model\ALRM_V2_GITHUB\data\raw_spx.csv",
}
OUT_DIR = r"C:/Model/ALRM_V3/reports/audit_out"

CRYPTO = {"BTC", "ETH", "SOL"}
COST_BPS = [0, 5, 15, 30, 50]
REPORT_COST = 15                    # cost level used for default printed verdict grid

DEFAULT_CASH_RATE = 0.04            # used only if CASH_RATE_CSV is None
CASH_RATE_CSV = r"data\raw\us_3m_tbill.csv"                # CSV: date, annual T-bill rate as decimal (0.045)

SPLIT_DATE = "2022-01-01"           # PRE < split <= OOS. Fix this up front.
SPLIT_OVERRIDE = {"SOL": "2024-01-01"}   # SOL history is short
MIN_SEG_YEARS = 2.0                 # skip split if either side shorter

WARMUP = 260                        # bars dropped so every model has full history
BOOT_ITERS = 2000
BOOT_BLOCK = 20                     # mean block length (bars)
BOOT_CHUNK = 250
SEED = 42

RUN_PLATEAU = True

PAIRS = [
    ("BLEND_DMA_OAC", "DMA_V1"), ("BLEND_DMA_OAC", "OPTION_AC_V1"),
    ("BLEND_DMA_OAC", "@EXPOBH"), ("BLEND_OAC_VT", "OPTION_AC_V1"),
    ("BLEND_OAC_VT", "VOLTARGET_V1"), ("BLEND_OAC_VT", "@EXPOBH"),
    ("DMA_V1", "DMA200"),
    ("DMA_V1", "VOL_ONLY"),
    ("DMA_V1", "@EXPOBH"),
    ("OPTION_AC_V1", "@EXPOBH"),
    ("VOLTARGET_V1", "@EXPOBH"),
    ("OPTION_AC_V1", "VOLTARGET_V1"),
    ("OPTION_AC_V1", "DMA_V1"),
    ("VOLTARGET_V1", "DMA_V1"),
]

DMA_V1_CFG = dict(
    windows=[100, 150, 200, 250],
    vol_target=0.20,
    vol_window=40,
    trend_band=0.05,
    rebalance_band=0.05,
    max_exp=1.0,
    min_exp=0.0,
)


def periods_per_year(asset):
    return 365 if asset.upper() in CRYPTO else 252


def load_close(path):
    df = pd.read_csv(path)
    cols = {c.lower().strip(): c for c in df.columns}
    dcol = next((cols[k] for k in ("date", "datetime", "timestamp", "time") if k in cols), df.columns[0])
    ccol = next((cols[k] for k in ("close", "adj close", "adj_close", "price", "value") if k in cols), None)
    
    if ccol is None:
        raise ValueError(f"no usable price column in {path}: {list(df.columns)}")

    idx = pd.to_datetime(df[dcol], errors="coerce", utc=True).dt.tz_localize(None)
    s = pd.Series(pd.to_numeric(df[ccol], errors="coerce").values, index=idx)
    s = s[~s.index.isna()].dropna().sort_index()
    s = s[~s.index.duplicated(keep="last")]
    return s[s > 0].astype(float).rename("close")


def load_all(assets):
    out = {}
    for a in assets:
        p = DATA_FILES.get(a)
        if not p or not os.path.exists(p):
            print(f"[skip] {a}: file not found ({p})")
            continue
        s = load_close(p)
        yrs = (s.index[-1] - s.index[0]).days / 365.25
        opy = len(s) / yrs
        flag = "" if abs(opy / periods_per_year(a) - 1) < 0.10 else f"  <-- WARNING: {opy:.0f} rows/yr vs assumed {periods_per_year(a)}"
        print(f"{a}: {len(s)} rows {s.index[0].date()} -> {s.index[-1].date()}{flag}")
        out[a] = s
    return out


def rf_series(index):
    if CASH_RATE_CSV and os.path.exists(CASH_RATE_CSV):
        c = pd.read_csv(CASH_RATE_CSV, index_col=0, parse_dates=True).iloc[:, 0].astype(float)
        return c.reindex(index.union(c.index)).ffill().reindex(index).bfill()
    return pd.Series(DEFAULT_CASH_RATE, index=index)


def apply_deadband(series, band):
    x = series.to_numpy(dtype=float)
    out = np.zeros_like(x)
    cur = np.nan
    for i, v in enumerate(x):
        if np.isnan(v):
            continue
        if np.isnan(cur) or abs(v - cur) >= band:
            cur = v
        out[i] = cur
    return pd.Series(out, index=series.index)


def _vol_scale(close, ppy, p):
    vol = close.pct_change().rolling(p["vol_window"]).std() * np.sqrt(ppy)
    return (p["vol_target"] / vol).clip(0, p["max_exp"]).fillna(0)


def dma_v1(close, asset, ppy, **override):
    p = {**DMA_V1_CFG, **override}
    scores = []
    for w in p["windows"]:
        dma = close.rolling(w).mean()
        band = p["trend_band"]
        scores.append(((close / dma - 1 + band) / (2 * band)).clip(0, 1))
    trend = pd.concat(scores, axis=1).mean(axis=1, skipna=False)
    tgt = (trend * _vol_scale(close, ppy, p)).clip(p["min_exp"], p["max_exp"])
    return apply_deadband(tgt, p["rebalance_band"])


def dma200(close, asset, ppy):
    dma = close.rolling(200).mean()
    return (close > dma).astype(float).where(dma.notna(), 0.0)


def vol_only(close, asset, ppy):
    p = DMA_V1_CFG
    return apply_deadband(_vol_scale(close, ppy, p).clip(p["min_exp"], p["max_exp"]), p["rebalance_band"])


def option_ac_v1(close, asset, ppy):
    DMA_WINDOW = 200
    VOL_WINDOW = 40
    VOL_TARGET = 0.20
    MAX_EXPOSURE = 1.0
    BEAR_FLOOR = 0.25

    dma200 = close.rolling(DMA_WINDOW).mean()
    trend_raw = close > dma200
    returns = close.pct_change()
    realized_vol = returns.rolling(VOL_WINDOW).std() * np.sqrt(ppy)
    raw_exposure = (VOL_TARGET / realized_vol).clip(upper=MAX_EXPOSURE)
    exposure = pd.Series(
        np.where(trend_raw, np.maximum(BEAR_FLOOR, raw_exposure), BEAR_FLOOR),
        index=close.index
    )
    return exposure.fillna(BEAR_FLOOR)


def voltarget_v1(close, asset, ppy):
    VOL_WINDOW = 40
    VOL_TARGET = 0.20
    MAX_EXPOSURE = 1.0

    returns = close.pct_change()
    realized_vol = returns.rolling(VOL_WINDOW).std() * np.sqrt(ppy)
    exposure = (VOL_TARGET / realized_vol).clip(upper=MAX_EXPOSURE)
    return exposure.fillna(0.0)


STRATEGIES = {
    "DMA_V1": dma_v1,
    "DMA200": dma200,
    "VOL_ONLY": vol_only,
    "OPTION_AC_V1": option_ac_v1,
    "VOLTARGET_V1": voltarget_v1,
}
def blend(*names):
    def fn(close, asset, ppy):
        ts = [STRATEGIES[n](close, asset, ppy).fillna(0.0) for n in names]
        return sum(ts) / len(ts)
    return fn

STRATEGIES["BLEND_DMA_OAC"] = blend("DMA_V1", "OPTION_AC_V1")
STRATEGIES["BLEND_OAC_VT"] = blend("OPTION_AC_V1", "VOLTARGET_V1")


def simulate_one(close, target, ppy, cost_bps, rf_ann):
    ret = close.pct_change().fillna(0.0)
    pos = target.reindex(close.index).shift(1).fillna(0.0).clip(0.0, 1.0)
    turn = pos.diff().abs().fillna(pos.abs())
    rf_d = rf_ann / ppy
    r = pos * ret + (1 - pos) * rf_d - turn * cost_bps / 1e4
    s = slice(WARMUP, None)
    return r.iloc[s], pos.iloc[s], ret.iloc[s], rf_d.iloc[s]


def metrics(r, pos, rf_d, ppy):
    years = max(len(r) / ppy, 0.01)
    eq = (1 + r).cumprod()
    cagr = eq.iloc[-1] ** (1 / years) - 1
    ex = r - rf_d
    sd = ex.std()
    sharpe = ex.mean() / sd * np.sqrt(ppy) if sd > 0 else np.nan
    dd = (eq / eq.cummax() - 1).min()
    return {
        "CAGR": cagr,
        "Vol": r.std() * np.sqrt(ppy),
        "Sharpe": sharpe,
        "MaxDD": dd,
        "Calmar": cagr / abs(dd) if dd < 0 else np.nan,
        "AvgExp": pos.mean(),
        "Turnover": pos.diff().abs().sum() / years,
        "Years": years,
    }


def make_windows(index, ppy, asset):
    w = {"FULL": index}
    split = pd.Timestamp(SPLIT_OVERRIDE.get(asset, SPLIT_DATE))
    pre, post = index[index < split], index[index >= split]
    if len(pre) / ppy >= MIN_SEG_YEARS and len(post) / ppy >= MIN_SEG_YEARS:
        w["PRE"], w["OOS"] = pre, post
    return w


@lru_cache(maxsize=3)
def _indices(n, B, block, seed):
    rng = np.random.default_rng(seed)
    p = 1.0 / block
    idx = np.empty((B, n), dtype=np.int32)
    idx[:, 0] = rng.integers(0, n, B)
    for t in range(1, n):
        restart = rng.random(B) < p
        idx[:, t] = np.where(restart, rng.integers(0, n, B), (idx[:, t - 1] + 1) % n)
    return idx


def _sharpe_calmar(R, RF, ppy):
    ex = R - RF
    sd = ex.std(axis=1, ddof=1)
    sh = np.where(sd > 0, ex.mean(axis=1) / sd * np.sqrt(ppy), np.nan)
    eq = np.cumprod(1 + R, axis=1)
    years = R.shape[1] / ppy
    cagr = eq[:, -1] ** (1 / years) - 1
    dd = (eq / np.maximum.accumulate(eq, axis=1) - 1).min(axis=1)
    cal = np.where(dd < 0, cagr / np.abs(dd), np.nan)
    return sh, cal


def _label(lo, hi):
    if np.isnan(lo) or np.isnan(hi):
        return "n/a"
    return "BEATS" if lo > 0 else ("LOSES" if hi < 0 else "TIE")


def paired_bootstrap(rA, rB, rf, ppy, iters):
    n = len(rA)
    idx = _indices(n, iters, BOOT_BLOCK, SEED)
    dS = np.empty(iters)
    dC = np.empty(iters)
    for s in range(0, iters, BOOT_CHUNK):
        ii = idx[s:s + BOOT_CHUNK]
        sa, ca = _sharpe_calmar(rA[ii], rf[ii], ppy)
        sb, cb = _sharpe_calmar(rB[ii], rf[ii], ppy)
        dS[s:s + BOOT_CHUNK] = sa - sb
        dC[s:s + BOOT_CHUNK] = ca - cb
    pa = _sharpe_calmar(rA[None, :], rf[None, :], ppy)
    pb = _sharpe_calmar(rB[None, :], rf[None, :], ppy)
    out = {}
    for name, d, pt in (("dSharpe", dS, pa[0][0] - pb[0][0]), ("dCalmar", dC, pa[1][0] - pb[1][0])):
        lo, hi = np.nanpercentile(d, [2.5, 97.5])
        out[name] = pt
        out[name + "_lo"] = lo
        out[name + "_hi"] = hi
        out[name + "_P>0"] = float(np.nanmean(d > 0))
        out[name + "_Verdict"] = _label(lo, hi)
    return out


def causality_check(fn, close, asset, ppy, full):
    n = len(close)
    worst = 0.0
    for k in (int(n * 0.5), int(n * 0.8), n - 1):
        a = fn(close.iloc[:k + 1], asset, ppy).iloc[-1]
        b = full.iloc[k]
        if np.isnan(a) and np.isnan(b):
            continue
        if np.isnan(a) or np.isnan(b):
            return False, np.nan
        worst = max(worst, abs(a - b))
    return worst < 1e-8, worst


def plateau(asset, close, ppy, rf_ann, cost):
    rows = []
    for vt in (0.15, 0.20, 0.25):
        for tb in (0.03, 0.05, 0.08):
            t = dma_v1(close, asset, ppy, vol_target=vt, trend_band=tb)
            r, pos, _, rf_d = simulate_one(close, t, ppy, cost, rf_ann)
            m = metrics(r, pos, rf_d, ppy)
            rows.append({"vol_target": vt, "trend_band": tb, "Sharpe": m["Sharpe"], "Calmar": m["Calmar"]})
    df = pd.DataFrame(rows)
    for col in ("Sharpe", "Calmar"):
        g = df.pivot(index="vol_target", columns="trend_band", values=col)
        spread = (g.values.max() - g.values.min()) / abs(g.values.mean())
        print(f"\n  Plateau {asset} {col} @ {cost}bps  (spread/mean = {spread:.0%})")
        print(g.to_string(float_format=lambda x: f"{x:.3f}"))
    df.insert(0, "Asset", asset)
    return df


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--assets", default=",".join(DATA_FILES))
    ap.add_argument("--no-plateau", action="store_true")
    args = ap.parse_args()

    iters = 300 if args.quick else BOOT_ITERS
    os.makedirs(OUT_DIR, exist_ok=True)

    prices = load_all([a.strip().upper() for a in args.assets.split(",")])
    met_rows = []
    plat = []
    skipped = set()
    all_targets = {}

    for asset, close in prices.items():
        ppy = periods_per_year(asset)
        rf_ann = rf_series(close.index)
        print(f"\n{'=' * 100}\n{asset}\n{'=' * 100}")

        targets = {}
        for name, fn in STRATEGIES.items():
            try:
                t = fn(close, asset, ppy).reindex(close.index)
            except NotImplementedError:
                skipped.add(name)
                continue

            ok, w = causality_check(fn, close, asset, ppy, t)
            print(f"  causality {name:<13} {'PASS' if ok else f'FAIL maxdiff={w}'}")
            targets[name] = t

        all_targets[asset] = targets.copy()

        if RUN_PLATEAU and not args.no_plateau:
            plat.append(plateau(asset, close, ppy, rf_ann, REPORT_COST))

        for cost in COST_BPS:
            sims = {n: simulate_one(close, t, ppy, cost, rf_ann) for n, t in targets.items()}
            if not sims:
                continue

            first = next(iter(sims.values()))
            ret_s, rf_d = first[2], first[3]
            windows = make_windows(ret_s.index, ppy, asset)

            for wname, widx in windows.items():
                R = {n: s[0].loc[widx] for n, s in sims.items()}
                P = {n: s[1].loc[widx] for n, s in sims.items()}
                rfw, retw = rf_d.loc[widx], ret_s.loc[widx]

                R["BH"] = retw
                P["BH"] = pd.Series(1.0, index=widx)

                for n in list(sims):
                    e = P[n].mean()
                    R[f"EXPOBH({n})"] = e * retw + (1 - e) * rfw
                    P[f"EXPOBH({n})"] = pd.Series(e, index=widx)

                rows = []
                for n in R:
                    m = metrics(R[n], P[n], rfw, ppy)
                    rows.append({"Asset": asset, "Cost": cost, "Window": wname, "Strategy": n, **m})

                met_rows.extend(rows)

                if cost == REPORT_COST and wname in ("FULL", "OOS"):
                    show = pd.DataFrame(rows).drop(columns=["Asset", "Cost", "Window"])
                    print(f"\n{asset} @ {cost}bps [{wname}]")
                    print(show.to_string(index=False))

    # Save metrics CSV
    met_df = pd.DataFrame(met_rows)
    met_df.to_csv(os.path.join(OUT_DIR, "audit_metrics.csv"), index=False)

    # Save plateau CSV if available
    if plat:
        pd.concat(plat).to_csv(os.path.join(OUT_DIR, "audit_plateau.csv"), index=False)

    # Full cost sweep verdict calculations using asset-scoped targets
    ver_rows = []
    for asset, close in prices.items():
        ppy = periods_per_year(asset)
        rf_ann = rf_series(close.index)
        asset_targets = all_targets.get(asset, {})
        if not asset_targets:
            continue

        for cost in COST_BPS:
            sims = {n: simulate_one(close, t, ppy, cost, rf_ann) for n, t in asset_targets.items()}
            first = next(iter(sims.values()))
            ret_s, rf_d = first[2], first[3]
            windows = make_windows(ret_s.index, ppy, asset)

            for wname, widx in windows.items():
                R = {n: sims[n][0].loc[widx] for n in sims}
                retw = ret_s.loc[widx]
                rfw = rf_d.loc[widx]
                R["BH"] = retw
                for n in list(sims):
                    e = sims[n][1].loc[widx].mean()
                    R[f"EXPOBH({n})"] = e * retw + (1 - e) * rfw

                for A, B in PAIRS:
                    b_key = f"EXPOBH({A})" if B == "@EXPOBH" else B
                    if A not in R or b_key not in R:
                        continue
                    res = paired_bootstrap(
                        R[A].to_numpy(),
                        R[b_key].to_numpy(),
                        rfw.to_numpy(),
                        ppy,
                        iters
                    )
                    ver_rows.append({
                        "Asset": asset, "Cost": cost, "Window": wname, "A": A, "B": b_key, **res
                    })

    if ver_rows:
        ver_df = pd.DataFrame(ver_rows)
        ver_df.to_csv(os.path.join(OUT_DIR, "audit_verdicts.csv"), index=False)

        # Loop through each cost tier in COST_BPS to generate and save individual grid files
        for cost in COST_BPS:
            rep_ver = ver_df[ver_df["Cost"] == cost]
            if rep_ver.empty:
                continue

            # Sharpe Grid
            rep_ver_copy = rep_ver.copy()
            rep_ver_copy["Cell"] = rep_ver_copy.apply(lambda r: f"{r['dSharpe_Verdict']} ({r['dSharpe']:+.2f})", axis=1)
            grid = rep_ver_copy.pivot_table(index=["Window", "A", "B"], columns="Asset", values="Cell", aggfunc="first")
            
            grid.to_csv(os.path.join(OUT_DIR, f"audit_verdict_grid_{cost}bps.csv"))

            # Calmar Grid
            rep_ver_copy["CCell"] = rep_ver_copy.apply(lambda r: f"{r['dCalmar_Verdict']} ({r['dCalmar']:+.2f})", axis=1)
            cgrid = rep_ver_copy.pivot_table(index=["Window", "A", "B"], columns="Asset", values="CCell", aggfunc="first")
            
            cgrid.to_csv(os.path.join(OUT_DIR, f"audit_calmar_grid_{cost}bps.csv"))

            # Print default reporting cost grid to console
            if cost == REPORT_COST:
                print("\n" + "=" * 100 + f"\nVERDICT GRID  dSharpe (A minus B), 95% paired block-bootstrap CI @ {REPORT_COST}bps\n" + "=" * 100)
                print(grid.fillna("-").to_string())

                print("\n" + "=" * 100 + f"\nVERDICT GRID  dCalmar (A minus B), 95% paired block-bootstrap CI @ {REPORT_COST}bps\n" + "=" * 100)
                print(cgrid.fillna("-").to_string())

    print(f"\nSaved all artifacts & multi-cost grids to {OUT_DIR}")


if __name__ == "__main__":
    main()
