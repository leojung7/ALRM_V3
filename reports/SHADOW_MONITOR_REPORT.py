# ============================================================
# SHADOW_MONITOR_REPORT.py
# ============================================================
# ALRM V3
#
# Monthly Shadow Monitor Report
#
# Production:
#     OPTION_AC_V1
#
# Shadow:
#     DMA_V1
#
# Reads:
#     logs/signal_history_v2.csv, falling back to signal_history.csv
#
# Outputs:
#     reports/shadow_monitor/latest_report.csv
# ============================================================

from pathlib import Path

import pandas as pd

# ============================================================
# PATHS
# ============================================================

ROOT_DIR = Path(__file__).resolve().parent.parent

HISTORY_FILE = ROOT_DIR / "logs" / "signal_history_v2.csv"
LEGACY_HISTORY_FILE = ROOT_DIR / "logs" / "signal_history.csv"

OUTPUT_DIR = ROOT_DIR / "reports" / "shadow_monitor"

OUTPUT_FILE = OUTPUT_DIR / "latest_report.csv"

MAX_ALLOWED_AGE_DAYS = 3
IWM_MONITORING_MODELS = "OPTION_AC_V1|DMA_V1|VOLTARGET_V1"
FAIL_CLOSED_STATUSES = {
    "STALE_FIRST",
    "DATA_INVALID",
    "DATA_PENDING",
    "FAIL_CLOSED",
}


def _mean(values):
    return pd.to_numeric(values, errors="coerce").mean()


def _last_value(subset, column, default=""):
    if column not in subset:
        return default
    values = subset[column].dropna()
    return values.iloc[-1] if not values.empty else default


def build_report():
    if HISTORY_FILE.exists():
        history_file = HISTORY_FILE
    elif LEGACY_HISTORY_FILE.exists():
        history_file = LEGACY_HISTORY_FILE
    else:
        raise FileNotFoundError(
            "Missing signal history files: "
            f"{HISTORY_FILE} and {LEGACY_HISTORY_FILE}"
        )

    df = pd.read_csv(history_file)

    if df.empty:
        raise ValueError(
            f"Signal history file is empty: {history_file}"
        )
    if "asset" not in df:
        raise ValueError(
            f"Signal history file has no asset column: {history_file}"
        )

    if "timestamp" in df:
        timestamps = pd.to_datetime(
            df["timestamp"],
            utc=True,
            errors="coerce",
        )
    else:
        timestamps = pd.Series(
            pd.NaT,
            index=df.index,
            dtype="datetime64[ns, UTC]",
        )

    df = df.copy()
    df["_monitor_timestamp"] = timestamps
    now = pd.Timestamp.now(tz="UTC")
    rows = []
    stale_assets = []

    for asset in sorted(df["asset"].dropna().unique()):
        subset = df[df["asset"] == asset].copy()
        statuses = (
            subset["freshness_status"].fillna("").astype(str).str.upper()
            if "freshness_status" in subset
            else pd.Series("", index=subset.index)
        )
        metric_subset = (
            subset[statuses == "FRESH"]
            if "freshness_status" in subset
            else subset
        )
        valid_timestamps = subset["_monitor_timestamp"].dropna()

        if valid_timestamps.empty or subset["_monitor_timestamp"].isna().any():
            record_age_days = float("inf")
        else:
            record_age_days = max(
                0.0,
                (now - valid_timestamps.max()).total_seconds() / 86400,
            )

        is_fresh = record_age_days <= MAX_ALLOWED_AGE_DAYS
        if not is_fresh:
            stale_assets.append(str(asset))

        production = pd.to_numeric(
            metric_subset.get(
                "production_exposure",
                pd.Series(index=metric_subset.index),
            ),
            errors="coerce",
        )
        shadow = pd.to_numeric(
            metric_subset.get(
                "shadow_exposure",
                pd.Series(index=metric_subset.index),
            ),
            errors="coerce",
        )
        difference = (production - shadow).abs()

        if (
            "production_signal" in metric_subset
            and "shadow_signal" in metric_subset
        ):
            agreement_rate = round(
                100
                * (
                    metric_subset["production_signal"]
                    == metric_subset["shadow_signal"]
                ).mean(),
                2,
            )
        else:
            agreement_rate = float("nan")

        rows.append(
            {
                "asset": asset,
                "asset_scope": _last_value(subset, "asset_scope"),
                "records": len(subset),
                "fresh_records": int((statuses == "FRESH").sum())
                if "freshness_status" in subset
                else len(subset),
                "fail_closed_records": int(
                    statuses.isin(FAIL_CLOSED_STATUSES).sum()
                ),
                "bear_floor_records": int(
                    (statuses == "BEAR_FLOOR").sum()
                ),
                "avg_production_exposure": round(_mean(production), 4),
                "avg_shadow_exposure": round(_mean(shadow), 4),
                "avg_difference": round(difference.mean(), 4),
                "max_difference": round(difference.max(), 4),
                "agreement_rate": agreement_rate,
                "LAST_RECORD_AGE_DAYS": record_age_days,
                "STALE_MONITOR_STATUS": "PASS" if is_fresh else "FAIL",
                "REPOSITORY_ACTIVITY_STATUS": (
                    "ACTIVE" if is_fresh else "INACTIVE"
                ),
                "avg_iwm_voltarget_exposure": round(
                    _mean(
                        metric_subset.get(
                            "iwm_voltarget_exposure",
                            pd.Series(index=metric_subset.index),
                        )
                    ),
                    4,
                ),
                "iwm_monitoring_models": IWM_MONITORING_MODELS,
                "iwm_voltarget_model": _last_value(
                    subset,
                    "iwm_voltarget_model",
                ),
                "iwm_option_ac_sha256": _last_value(
                    subset,
                    "iwm_option_ac_sha256",
                ),
                "iwm_dma_sha256": _last_value(
                    subset,
                    "iwm_dma_sha256",
                ),
                "iwm_voltarget_sha256": _last_value(
                    subset,
                    "iwm_voltarget_sha256",
                ),
                "monitoring_only": bool(
                    _last_value(subset, "monitoring_only", False)
                ),
                "owner_decision": _last_value(subset, "owner_decision"),
                "governance_hash": _last_value(subset, "governance_hash"),
                "PERIOD_TYPE": _last_value(subset, "PERIOD_TYPE"),
            }
        )

    report = pd.DataFrame(rows)

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    report.to_csv(
        OUTPUT_FILE,
        index=False
    )

    print()
    print("=" * 60)
    print("SHADOW MONITOR REPORT")
    print("=" * 60)
    print(report.to_string(index=False))
    print()
    print(
        f"Report saved: {OUTPUT_FILE}"
    )

    if stale_assets:
        raise RuntimeError(
            "Signal history is stale for "
            f"{', '.join(stale_assets)}; maximum allowed is "
            f"{MAX_ALLOWED_AGE_DAYS} days"
        )


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":
    build_report()
