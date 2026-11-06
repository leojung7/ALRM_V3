import hashlib
import json
import sys
from datetime import date, datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from models.dma_v1 import dma_v1
from models.option_ac_v1 import option_ac_v1
from models.voltarget_v1 import voltarget_v1
from reports import SHADOW_MONITOR_REPORT as monitor_report
from signals import ALRM_SIGNAL_RUNNER as live_runner
from signals.data_freshness import Freshness


def test_iwm_matrix_uses_frozen_models_without_changing_certified_parameters():
    rng = np.random.default_rng(219)
    close = pd.Series(
        100 * np.cumprod(1 + rng.normal(0.0003, 0.012, 900)),
        index=pd.date_range("2020-01-01", periods=900, freq="D"),
    )

    matrix = live_runner.iwm_monitoring_exposures(close, 252)

    assert set(matrix) == {"OPTION_AC_V1", "DMA_V1", "VOLTARGET_V1"}
    assert np.isclose(
        matrix["OPTION_AC_V1"],
        option_ac_v1(close, "IWM", 252).iloc[-1],
    )
    assert np.isclose(matrix["DMA_V1"], dma_v1(close, "IWM", 252).iloc[-1])
    assert np.isclose(
        matrix["VOLTARGET_V1"],
        voltarget_v1(close, "IWM", 252).iloc[-1],
    )
    assert live_runner.OAC_FLOOR == 0.10
    assert live_runner.PRODUCTION_MODEL == "OPTION_AC_V1"
    assert live_runner.SHADOW_MODEL == "DMA_V1"
    assert live_runner.IWM_MONITORING_MODELS == (
        "OPTION_AC_V1",
        "DMA_V1",
        "VOLTARGET_V1",
    )


def test_stale_assets_without_valid_history_generate_bootstrap_records(
    tmp_path,
    monkeypatch,
    capsys,
):
    fixed_now = datetime(2026, 10, 31, 18, 30, tzinfo=timezone.utc)

    class FixedDateTime(datetime):
        @classmethod
        def now(cls, tz=None):
            return fixed_now if tz else fixed_now.replace(tzinfo=None)

    data_files = {}
    dates = pd.date_range("2020-01-01", periods=900, freq="D")
    rng = np.random.default_rng(42)
    for asset in ("SPX", "NDX", "BTC", "ETH", "SOL", "IWM"):
        path = tmp_path / f"raw_{asset.lower()}.csv"
        close = 100 * np.cumprod(1 + rng.normal(0.0002, 0.01, len(dates)))
        pd.DataFrame({
            "Date": dates.strftime("%Y-%m-%d"),
            "Close": close,
        }).to_csv(path, index=False)
        if asset != "IWM":
            data_files[asset] = path

    history_path = tmp_path / "logs" / "signal_history_v2.csv"
    monkeypatch.setattr(live_runner, "datetime", FixedDateTime)
    monkeypatch.setattr(live_runner, "HISTORY_FILE", history_path)
    monkeypatch.setattr(
        live_runner, "LEGACY_HISTORY_FILE",
        tmp_path / "logs" / "signal_history.csv",
    )
    monkeypatch.setattr(live_runner, "LOG_DIR", tmp_path / "logs")
    monkeypatch.setattr(live_runner, "OUTPUT_JSON", tmp_path / "current_signal.json")
    monkeypatch.setattr(live_runner, "DATA_FILES", data_files)
    monkeypatch.setattr(live_runner, "IWM_DATA_FILE", tmp_path / "raw_iwm.csv")
    validation_path = tmp_path / "crypto_validation.json"
    monkeypatch.setattr(
        live_runner,
        "CRYPTO_VALIDATION_FILE",
        validation_path,
    )
    validation_assets = {}
    for asset in ("BTC", "ETH", "SOL"):
        path = data_files[asset]
        validation_assets[asset] = {
            "status": "VALID",
            "accepted_as_of": pd.read_csv(path)["Date"].iloc[-1],
            "output_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "errors": [],
        }
    validation_path.write_text(json.dumps({
        "assets": validation_assets,
    }))

    history_path.parent.mkdir(parents=True, exist_ok=True)
    invalid_btc_history = {
        column: "" for column in live_runner.SIGNAL_HISTORY_COLUMNS
    }
    invalid_btc_history.update({
        "asset": "BTC",
        "production_exposure": "UNKNOWN_PRE_SCHEMA",
        "shadow_exposure": "UNKNOWN_PRE_SCHEMA",
    })
    valid_stale_history = []
    for asset in ("ETH", "SOL"):
        row = {column: "" for column in live_runner.SIGNAL_HISTORY_COLUMNS}
        row.update({
            "asset": asset,
            "production_signal": "RISK_ON",
            "production_exposure": 0.63,
            "shadow_signal": "RISK_OFF",
            "shadow_exposure": 0.47,
        })
        valid_stale_history.append(row)
    pd.DataFrame(
        [invalid_btc_history, *valid_stale_history],
        columns=live_runner.SIGNAL_HISTORY_COLUMNS,
    ).to_csv(history_path, index=False)

    def freshness(asset, _as_of, _now):
        if asset in {"BTC", "ETH", "SOL", "IWM"}:
            return Freshness("STALE_FIRST", 1, date(2026, 10, 30))
        return Freshness("FRESH", 0, date(2026, 10, 28))

    monkeypatch.setattr(live_runner, "check_freshness", freshness)
    live_runner.main()

    output = json.loads((tmp_path / "current_signal.json").read_text())
    assert tuple(output["assets"]) == live_runner.ASSET_ORDER
    assert all(
        "production_signal" in output["assets"][asset]
        for asset in live_runner.ASSET_ORDER
    )
    iwm_output = output["assets"]["IWM"]
    btc_output = output["assets"]["BTC"]
    for asset in ("ETH", "SOL"):
        withheld = output["assets"][asset]
        assert withheld["signal_generation"] == "WITHHELD"
        assert withheld["production_signal"] == "MISSING"
        assert withheld["shadow_signal"] == "MISSING"
        assert withheld["signals_actionable"] is False
        assert withheld["production_exposure"] == 0.63
        assert withheld["shadow_exposure"] == 0.47
    assert iwm_output["signal_generation"] == "BOOTSTRAP"
    assert iwm_output["freshness_status"] == "STALE_FIRST"
    assert np.isfinite(iwm_output["production_exposure"])
    assert np.isfinite(iwm_output["shadow_exposure"])
    assert np.isfinite(iwm_output["iwm_voltarget_exposure"])
    assert btc_output["signal_generation"] == "BOOTSTRAP"
    assert btc_output["freshness_status"] == "STALE_FIRST"
    assert np.isfinite(btc_output["production_exposure"])
    assert np.isfinite(btc_output["shadow_exposure"])
    history = pd.read_csv(history_path)
    iwm_history = history[history["asset"] == "IWM"]
    btc_history = history[history["asset"] == "BTC"]
    assert len(iwm_history) == 1
    assert iwm_history.iloc[0]["signal_generation"] == "BOOTSTRAP"
    assert len(btc_history) == 2
    assert btc_history.iloc[-1]["signal_generation"] == "BOOTSTRAP"
    log = capsys.readouterr().out
    assert "[BOOTSTRAP] IWM: no prior valid exposure pair" in log
    assert "[BOOTSTRAP] BTC: no prior valid exposure pair" in log

    validation_assets["BTC"] = {
        "status": "INVALID",
        "accepted_as_of": "2026-10-30",
        "output_sha256": hashlib.sha256(
            data_files["BTC"].read_bytes()
        ).hexdigest(),
        "errors": [{
            "code": "missing_calendar_dates",
            "dates": ["2026-10-31"],
        }],
    }
    validation_path.write_text(json.dumps({
        "assets": validation_assets,
    }))
    history = pd.read_csv(history_path)
    history[history["asset"] != "BTC"].to_csv(history_path, index=False)
    live_runner.main()
    invalid_output = json.loads(
        (tmp_path / "current_signal.json").read_text()
    )
    invalid_btc = invalid_output["assets"]["BTC"]
    assert invalid_btc["freshness_status"] == "DATA_INVALID"
    assert invalid_btc["signal_generation"] == "WITHHELD"
    assert invalid_btc["data_validation_errors"][0]["dates"] == [
        "2026-10-31"
    ]
    assert invalid_btc["production_exposure"] is None
    assert invalid_btc["shadow_exposure"] is None


def test_signal_output_requires_all_six_production_signals_in_canonical_order():
    assets = {}
    for asset in live_runner.ASSET_ORDER:
        assets[asset] = {
            "production_model": "OPTION_AC_V1",
            "production_signal": "RISK_ON",
            "production_exposure": 0.5,
            "shadow_model": "DMA_V1",
            "shadow_signal": "RISK_OFF",
            "shadow_exposure": 0.1,
            "freshness_status": "FRESH",
            "state": "ACTIVE",
            "signal_generation": "GENERATED",
            "signals_actionable": asset != "IWM",
        }

    output = {"assets": assets}
    live_runner.validate_signal_output(output, live_runner.ASSET_ORDER)
    assert tuple(output["assets"]) == (
        "SPX", "NDX", "IWM", "BTC", "ETH", "SOL"
    )
    assert all(
        output["assets"][asset]["production_signal"]
        for asset in ("BTC", "ETH", "SOL")
    )

    del output["assets"]["ETH"]["production_signal"]
    try:
        live_runner.validate_signal_output(output, live_runner.ASSET_ORDER)
    except ValueError as exc:
        assert "ETH" in str(exc)
        assert "production_signal" in str(exc)
    else:
        raise AssertionError("Missing crypto production signal must fail")

    withheld = output["assets"]["BTC"]
    withheld.update({
        "freshness_status": "STALE_FIRST",
        "state": "STALE",
        "signal_generation": "WITHHELD",
        "production_signal": "MISSING",
        "shadow_signal": "MISSING",
        "signals_actionable": False,
    })
    output["assets"]["ETH"]["production_signal"] = "RISK_ON"
    live_runner.validate_signal_output(output, live_runner.ASSET_ORDER)

    withheld["signals_actionable"] = True
    try:
        live_runner.validate_signal_output(output, live_runner.ASSET_ORDER)
    except ValueError as exc:
        assert "BTC" in str(exc)
        assert "inconsistent withheld state" in str(exc)
    else:
        raise AssertionError("Withheld signals cannot be actionable")

    withheld["signals_actionable"] = False
    withheld["shadow_signal"] = "RISK_OFF"
    try:
        live_runner.validate_signal_output(output, live_runner.ASSET_ORDER)
    except ValueError as exc:
        assert "BTC" in str(exc)
        assert "inconsistent withheld state" in str(exc)
    else:
        raise AssertionError("Withheld signals must both be missing")


def test_iwm_monitor_files_match_frozen_model_hashes():
    expected = {
        "option_ac_v1.py":
            "8453a1d2da028f9c9e8b24e0f8ed98019d2b4c62690991f8595ddcca626865e0",
        "dma_v1.py":
            "96a34d76c386769435f37bfbd086a424e787711f2f92966348f0031024d2d027",
        "voltarget_v1.py":
            "09e30b89ccd314d503061c36a7ca8b429394405a037cd9390771f52eea7790f6",
    }
    for filename, digest in expected.items():
        source = PROJECT_ROOT / "models" / filename
        assert hashlib.sha256(source.read_bytes()).hexdigest() == digest


def test_iwm_history_persists_voltarget_exposure_as_monitoring_only(
    tmp_path,
    monkeypatch,
):
    history_path = tmp_path / "signal_history_v2.csv"
    legacy_path = tmp_path / "signal_history.csv"
    monkeypatch.setattr(live_runner, "HISTORY_FILE", history_path)
    monkeypatch.setattr(live_runner, "LEGACY_HISTORY_FILE", legacy_path)
    output = {
        "assets": {
            "IWM": {
                "production_model": "OPTION_AC_V1",
                "production_signal": "RISK_ON",
                "production_exposure": 0.41,
                "shadow_model": "DMA_V1",
                "shadow_signal": "RISK_ON",
                "shadow_exposure": 0.52,
                "iwm_voltarget_model": "VOLTARGET_V1",
                "iwm_voltarget_exposure": 0.63,
                "monitoring_only": True,
                "owner_decision": "OWNER_DECISION_009",
                "asset_scope": "IWM_SHADOW_ONLY",
                "as_of": "2026-10-23",
                "freshness_status": "FRESH",
                "state": "ACTIVE",
                "signal_generation": "GENERATED",
                "stale_count": 0,
                "expected_as_of": "2026-10-23",
                "data_sha256": "data-hash",
                "runner_sha256": "runner-hash",
            }
        },
        "ALRM_IWM_SHADOW_START_DATE": "2026-10-25",
        "ALRM_FREEZE_DAY": None,
        "PERIOD_TYPE": "HISTORICAL",
        "governance_hash": "governance-hash",
        "iwm_monitoring_matrix": {
            "model_files": {
                "OPTION_AC_V1": {"sha256": "oac-hash"},
                "DMA_V1": {"sha256": "dma-hash"},
                "VOLTARGET_V1": {"sha256": "vt-hash"},
            }
        },
    }

    live_runner.append_signal_history("2026-10-23 20:00:00 UTC", output)

    recorded = pd.read_csv(history_path).iloc[0]
    assert recorded["iwm_voltarget_model"] == "VOLTARGET_V1"
    assert recorded["iwm_voltarget_exposure"] == 0.63
    assert recorded["monitoring_only"]
    assert recorded["owner_decision"] == "OWNER_DECISION_009"
    assert recorded["iwm_option_ac_sha256"] == "oac-hash"
    assert recorded["iwm_dma_sha256"] == "dma-hash"
    assert recorded["iwm_voltarget_sha256"] == "vt-hash"
    assert "iwm_voltarget_exposure" not in pd.read_csv(legacy_path).columns


def test_iwm_history_schema_upgrade_preserves_previous_v2_bytes(tmp_path):
    history_path = tmp_path / "signal_history_v2.csv"
    previous = pd.DataFrame([{
        "timestamp": "2026-10-22 20:00:00 UTC",
        "asset": "IWM",
        "production_model": "OPTION_AC_V1",
        "production_signal": "RISK_ON",
        "production_exposure": 0.4,
        "shadow_model": "DMA_V1",
        "shadow_signal": "RISK_ON",
        "shadow_exposure": 0.5,
        "asset_scope": "IWM_SHADOW_ONLY",
        "as_of": "2026-10-22",
        "freshness_status": "FRESH",
        "state": "ACTIVE",
        "signal_generation": "GENERATED",
        "stale_count": 0,
        "expected_as_of": "2026-10-22",
        "data_sha256": "data-hash",
        "runner_sha256": "runner-hash",
        "ALRM_IWM_SHADOW_START_DATE": "2026-10-25",
        "ALRM_FREEZE_DAY": "",
        "PERIOD_TYPE": "HISTORICAL",
        "governance_hash": "governance-hash",
    }])
    previous.to_csv(history_path, index=False)
    previous_bytes = history_path.read_bytes()

    live_runner.upgrade_history_schema(history_path)

    archived = tmp_path / "signal_history_v2_pre_iwm_matrix.csv"
    assert archived.read_bytes() == previous_bytes
    migrated = pd.read_csv(history_path)
    assert list(migrated.columns) == live_runner.SIGNAL_HISTORY_COLUMNS
    assert pd.isna(migrated.iloc[0]["iwm_voltarget_exposure"])


def test_monitor_report_includes_iwm_voltarget_descriptively(tmp_path, monkeypatch):
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    history_path = tmp_path / "signal_history_v2.csv"
    pd.DataFrame([{
        "timestamp": now,
        "asset": "IWM",
        "asset_scope": "IWM_SHADOW_ONLY",
        "freshness_status": "FRESH",
        "production_exposure": 0.41,
        "shadow_exposure": 0.52,
        "iwm_voltarget_exposure": 0.63,
        "iwm_voltarget_model": "VOLTARGET_V1",
        "iwm_option_ac_sha256": "oac-hash",
        "iwm_dma_sha256": "dma-hash",
        "iwm_voltarget_sha256": "vt-hash",
        "monitoring_only": True,
        "owner_decision": "OWNER_DECISION_009",
        "production_signal": "RISK_ON",
        "shadow_signal": "RISK_ON",
    }]).to_csv(history_path, index=False)

    output_dir = tmp_path / "report"
    monkeypatch.setattr(monitor_report, "HISTORY_FILE", history_path)
    monkeypatch.setattr(
        monitor_report,
        "LEGACY_HISTORY_FILE",
        tmp_path / "missing_legacy.csv",
    )
    monkeypatch.setattr(monitor_report, "OUTPUT_DIR", output_dir)
    monkeypatch.setattr(
        monitor_report,
        "OUTPUT_FILE",
        output_dir / "latest_report.csv",
    )

    monitor_report.build_report()
    result = pd.read_csv(output_dir / "latest_report.csv").iloc[0]

    assert result["avg_production_exposure"] == 0.41
    assert result["avg_shadow_exposure"] == 0.52
    assert result["avg_iwm_voltarget_exposure"] == 0.63
    assert result["iwm_monitoring_models"] == (
        "OPTION_AC_V1|DMA_V1|VOLTARGET_V1"
    )
    assert result["monitoring_only"]
    assert result["owner_decision"] == "OWNER_DECISION_009"
    assert result["iwm_option_ac_sha256"] == "oac-hash"
    assert result["iwm_dma_sha256"] == "dma-hash"
    assert result["iwm_voltarget_sha256"] == "vt-hash"
