from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from signals import ALRM_SIGNAL_RUNNER as runner


def _crypto_bars(path: Path, end: str = "2026-10-31") -> None:
    dates = pd.date_range("2025-01-01", end, freq="D")
    values = 100 * np.exp(
        np.arange(len(dates)) * 0.0001
        + 0.02 * np.sin(np.arange(len(dates)) / 9)
    )
    pd.DataFrame({
        "Date": dates.strftime("%Y-%m-%d"),
        "Open": values,
        "High": values * 1.01,
        "Low": values * 0.99,
        "Close": values,
        "Volume": 1000.0,
    }).to_csv(path, index=False)


def _equity_bars(path: Path) -> None:
    dates = pd.bdate_range(end="2026-10-30", periods=500)
    values = 100 * np.exp(
        np.arange(len(dates)) * 0.0001
        + 0.02 * np.sin(np.arange(len(dates)) / 9)
    )
    pd.DataFrame({
        "Date": dates.strftime("%Y-%m-%d"),
        "Close": values,
    }).to_csv(path, index=False)


def _pending_report(day: str) -> dict:
    return {
        "code": "newest_completed_day_provider_lag",
        "dates": [day],
        "provider": "yahoo/yfinance",
        "exchange_corroboration": {
            "binance": {
                "status": "HTTP_451",
                "http_status": 451,
                "detail": "HTTP Error 451: Unavailable For Legal Reasons",
            },
            "kraken": {
                "status": "CONFIRMED",
                "date": day,
                "completed": True,
            },
        },
    }


def test_crypto_pending_computes_and_displays_all_models_non_actionably(
    tmp_path,
    monkeypatch,
    capsys,
):
    fixed_now = datetime(2026, 11, 2, 2, tzinfo=timezone.utc)

    class FixedDateTime(datetime):
        @classmethod
        def now(cls, tz=None):
            return fixed_now if tz else fixed_now.replace(tzinfo=None)

    data_dir = tmp_path / "data"
    data_dir.mkdir()
    paths = {}
    for asset in ("BTC", "ETH", "SOL"):
        path = data_dir / f"raw_{asset.lower()}.csv"
        _crypto_bars(
            path,
            "2026-10-31" if asset == "BTC" else "2026-11-01",
        )
        paths[asset] = path
    for asset in ("SPX", "NDX"):
        path = data_dir / f"raw_{asset.lower()}.csv"
        _equity_bars(path)
        paths[asset] = path
    iwm_path = data_dir / "raw_iwm.csv"
    _equity_bars(iwm_path)

    validation_assets = {}
    for asset, path in paths.items():
        validation_assets[asset] = {
            "status": "VALID",
            "completed_through": "2026-11-01",
            "accepted_as_of": (
                "2026-10-31"
                if asset == "BTC"
                else "2026-11-01"
                if asset in {"ETH", "SOL"}
                else "2026-10-30"
            ),
            "output_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "errors": [],
            "warnings": [],
        }
    validation_assets["BTC"] = {
        **validation_assets["BTC"],
        "status": "PENDING",
        "errors": [],
        "warnings": [_pending_report("2026-11-01")],
    }
    validation_path = data_dir / "crypto_validation.json"
    validation_path.write_text(json.dumps({
        "completed_through": "2026-11-01",
        "assets": validation_assets,
    }))

    log_dir = tmp_path / "logs"
    monkeypatch.setattr(runner, "datetime", FixedDateTime)
    monkeypatch.setattr(runner, "DATA_FILES", paths)
    monkeypatch.setattr(runner, "IWM_DATA_FILE", iwm_path)
    monkeypatch.setattr(runner, "CRYPTO_VALIDATION_FILE", validation_path)
    monkeypatch.setattr(runner, "HISTORY_FILE", log_dir / "history_v2.csv")
    monkeypatch.setattr(runner, "LEGACY_HISTORY_FILE", log_dir / "history.csv")
    monkeypatch.setattr(runner, "LOG_DIR", log_dir)
    monkeypatch.setattr(runner, "OUTPUT_JSON", tmp_path / "current_signal.json")
    monkeypatch.setattr(runner, "IWM_SHADOW_START_DATE", "2026-10-25")

    runner.main()

    output = json.loads((tmp_path / "current_signal.json").read_text())
    pending = output["assets"]["BTC"]
    assert output["status"] == "PARTIAL_PENDING"
    assert output["signals_actionable"] is False
    assert output["production_routing"] is False
    assert output["capital_authorized"] is False
    assert pending["freshness_status"] == "DATA_PENDING"
    assert pending["state"] == "PENDING"
    assert pending["signal_generation"] == "PENDING"
    assert pending["as_of"] == "2026-10-31"
    assert pending["expected_as_of"] == "2026-11-01"
    assert pending["signals_actionable"] is False
    assert pending["production_routing"] is False
    assert pending["capital_authorized"] is False
    assert pending["monitoring_only"] is True
    assert pending["production_signal"] == "MISSING"
    assert pending["production_exposure"] is None
    assert pending["shadow_signal"] == "MISSING"
    assert pending["shadow_exposure"] is None
    assert pending["data_validation_errors"] == []
    assert pending["validation_warnings"] == [_pending_report("2026-11-01")]
    assert set(pending["monitoring_model_outputs"]) == {
        "OPTION_AC_V1",
        "DMA_V1",
        "VOLTARGET_V1",
    }
    assert all(
        np.isfinite(model["exposure"])
        for model in pending["monitoring_model_outputs"].values()
    )
    assert all(
        model["signal"] != "MISSING"
        for model in pending["monitoring_model_outputs"].values()
    )
    legacy_history = pd.read_csv(log_dir / "history.csv")
    assert "BTC" not in set(legacy_history["asset"])
    assert "DATA_PENDING" in capsys.readouterr().out


def test_pending_crypto_report_requires_kraken_confirmation_and_binance_451(
    tmp_path,
    monkeypatch,
):
    csv_path = tmp_path / "raw_btc.csv"
    _crypto_bars(csv_path)
    warning = _pending_report("2026-11-01")
    warning["exchange_corroboration"]["kraken"]["completed"] = False
    report_path = tmp_path / "crypto_validation.json"
    report_path.write_text(json.dumps({
        "completed_through": "2026-11-01",
        "assets": {
            "BTC": {
                "status": "PENDING",
                "completed_through": "2026-11-01",
                "errors": [],
                "warnings": [warning],
                "output_sha256": hashlib.sha256(
                    csv_path.read_bytes()
                ).hexdigest(),
            },
        },
    }))
    monkeypatch.setattr(runner, "CRYPTO_VALIDATION_FILE", report_path)

    _, errors = runner.crypto_validation_result("BTC", csv_path)

    assert any(
        error["code"] == "pending_validation_report_invalid"
        for error in errors
    )


def test_pending_crypto_report_rejects_non_451_binance_unavailability(
    tmp_path,
    monkeypatch,
):
    csv_path = tmp_path / "raw_btc.csv"
    _crypto_bars(csv_path)
    warning = _pending_report("2026-11-01")
    warning["exchange_corroboration"]["binance"] = {
        "status": "UNAVAILABLE",
        "http_status": 429,
        "detail": "HTTP Error 429: Too Many Requests",
    }
    report_path = tmp_path / "crypto_validation.json"
    report_path.write_text(json.dumps({
        "completed_through": "2026-11-01",
        "assets": {
            "BTC": {
                "status": "PENDING",
                "errors": [],
                "warnings": [warning],
                "output_sha256": hashlib.sha256(
                    csv_path.read_bytes()
                ).hexdigest(),
            },
        },
    }))
    monkeypatch.setattr(runner, "CRYPTO_VALIDATION_FILE", report_path)

    _, errors = runner.crypto_validation_result("BTC", csv_path)

    assert any(
        error["code"] == "pending_validation_report_invalid"
        for error in errors
    )
