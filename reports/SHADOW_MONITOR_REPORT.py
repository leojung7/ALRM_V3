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
#     logs/signal_history.csv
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

HISTORY_FILE = ROOT_DIR / "logs" / "signal_history.csv"

OUTPUT_DIR = ROOT_DIR / "reports" / "shadow_monitor"

OUTPUT_FILE = OUTPUT_DIR / "latest_report.csv"

# ============================================================
# REPORT
# ============================================================

def build_report():

    if not HISTORY_FILE.exists():
        raise FileNotFoundError(
            f"Missing history file: {HISTORY_FILE}"
        )

    df = pd.read_csv(HISTORY_FILE)

    if df.empty:
        raise ValueError(
            "signal_history.csv is empty"
        )

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    rows = []

    for asset in sorted(df["asset"].unique()):

        subset = (
            df[df["asset"] == asset]
            .copy()
        )

        rows.append(
            {
                "asset": asset,

                "records":
                    len(subset),

                "avg_production_exposure":
                    round(
                        subset[
                            "production_exposure"
                        ].mean(),
                        4
                    ),

                "avg_shadow_exposure":
                    round(
                        subset[
                            "shadow_exposure"
                        ].mean(),
                        4
                    ),

                "avg_difference":
                    round(
                        (
                            subset[
                                "production_exposure"
                            ]
                            -
                            subset[
                                "shadow_exposure"
                            ]
                        ).abs().mean(),
                        4
                    ),

                "max_difference":
                    round(
                        (
                            subset[
                                "production_exposure"
                            ]
                            -
                            subset[
                                "shadow_exposure"
                            ]
                        ).abs().max(),
                        4
                    ),

                "agreement_rate":
                    round(
                        100
                        *
                        (
                            subset[
                                "production_signal"
                            ]
                            ==
                            subset[
                                "shadow_signal"
                            ]
                        ).mean(),
                        2
                    )
            }
        )

    report = pd.DataFrame(rows)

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


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":
    build_report()
