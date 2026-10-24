from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import pytest

from data.update_market_data import TICKERS
from reports import SHADOW_MONITOR_REPORT as monitor
from signals import ALRM_SIGNAL_RUNNER as runner


def test_iwm_activation_adds_shadow_asset_without_changing_core_universe(
    monkeypatch,
):
    monkeypatch.setattr(
        runner,
        "DATA_FILES",
        {
            "SPX": Path("spx.csv"),
            "NDX": Path("ndx.csv"),
            "BTC": Path("btc.csv"),
            "ETH": Path("eth.csv"),
            "SOL": Path("sol.csv"),
        },
    )
    monkeypatch.setattr(runner, "IWM_DATA_FILE", Path("iwm.csv"))
    before_start = datetime(2026, 10, 22, 16, tzinfo=timezone.utc)
    activation_day = datetime(2026, 10, 23, 16, tzinfo=timezone.utc)

    before_assets = runner.active_asset_files(before_start, "2026-10-23")
    active_assets = runner.active_asset_files(activation_day, "2026-10-23")

    assert list(before_assets) == ["SPX", "NDX", "BTC", "ETH", "SOL"]
    assert list(active_assets) == ["SPX", "NDX", "BTC", "ETH", "SOL", "IWM"]
    assert TICKERS["IWM"] == "raw_iwm.csv"


def test_iwm_activation_rejects_invalid_date():
    with pytest.raises(ValueError, match="YYYY-MM-DD"):
        runner.active_asset_files(
            datetime(2026, 10, 23, tzinfo=timezone.utc),
            "10/23/2026",
        )


def test_iwm_is_written_to_signal_history(monkeypatch, tmp_path):
    history_path = tmp_path / "signal_history.csv"
    monkeypatch.setattr(runner, "HISTORY_FILE", history_path)
    monkeypatch.setattr(runner, "LOG_DIR", tmp_path)
    output = {
        "assets": {
            "IWM": {
                "production_model": "OPTION_AC_V1",
                "production_signal": "RISK_ON",
                "production_exposure": 0.75,
                "shadow_model": "DMA_V1",
                "shadow_signal": "RISK_ON",
                "shadow_exposure": 0.7,
                "as_of": "2026-10-22",
            },
        },
    }

    runner.append_signal_history("2026-10-23 16:00:00 UTC", output)

    history = pd.read_csv(history_path)
    assert history.iloc[-1]["asset"] == "IWM"
    assert history.iloc[-1]["production_model"] == "OPTION_AC_V1"
    assert history.iloc[-1]["production_exposure"] == 0.75


def test_shadow_monitor_includes_iwm_history(monkeypatch, tmp_path):
    history_path = tmp_path / "signal_history.csv"
    report_dir = tmp_path / "report"
    pd.DataFrame(
        [
            {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "asset": "IWM",
                "production_exposure": 0.75,
                "shadow_exposure": 0.7,
                "production_signal": "RISK_ON",
                "shadow_signal": "RISK_ON",
            },
        ],
    ).to_csv(history_path, index=False)
    monkeypatch.setattr(monitor, "HISTORY_FILE", history_path)
    monkeypatch.setattr(monitor, "OUTPUT_DIR", report_dir)
    monkeypatch.setattr(monitor, "OUTPUT_FILE", report_dir / "latest_report.csv")

    monitor.build_report()

    report = pd.read_csv(report_dir / "latest_report.csv")
    assert report["asset"].tolist() == ["IWM"]
