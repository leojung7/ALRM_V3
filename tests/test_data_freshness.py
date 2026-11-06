from datetime import datetime, timedelta, timezone
from pathlib import Path
import sys
import tempfile

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from signals.data_freshness import check_freshness
from signals.ALRM_SIGNAL_RUNNER import (
    DEFAULT_IWM_SHADOW_START_DATE,
    LEGACY_SIGNAL_HISTORY_COLUMNS,
    SIGNAL_HISTORY_COLUMNS,
    append_signal_history,
    classify_period,
    ensure_signal_history_file,
    enforce_boundary_immutability,
    governance_hash,
    iwm_shadow_is_active,
    stale_carry_forward,
    update_global_freshness_status,
    upgrade_history_schema,
)
from reports import SHADOW_MONITOR_REPORT as monitor


def test_missing_v2_history_is_bootstrapped_with_schema(tmp_path):
    history_path = tmp_path / "logs" / "signal_history_v2.csv"

    ensure_signal_history_file(history_path)

    assert pd.read_csv(history_path).empty
    assert list(pd.read_csv(history_path, nrows=0).columns) == (
        SIGNAL_HISTORY_COLUMNS
    )


def test_equity_staleness_thresholds_and_weekends():
    saturday = datetime(2026, 10, 24, 19, tzinfo=timezone.utc)
    assert check_freshness("SPX", "2026-10-23", saturday).status == "FRESH"

    friday_after_close = datetime(2026, 10, 23, 22, tzinfo=timezone.utc)
    one_session_stale = check_freshness(
        "SPX", "2026-10-22", friday_after_close
    )
    two_sessions_stale = check_freshness(
        "SPX", "2026-10-21", friday_after_close
    )
    assert (one_session_stale.status, one_session_stale.stale_count) == (
        "STALE_FIRST", 1
    )
    assert (two_sessions_stale.status, two_sessions_stale.stale_count) == (
        "BEAR_FLOOR", 2
    )


def test_equity_holiday_calendar():
    after_mlk_day = datetime(2026, 1, 20, 22, tzinfo=timezone.utc)
    one_session_stale = check_freshness(
        "IWM", "2026-01-16", after_mlk_day
    )
    two_sessions_stale = check_freshness(
        "IWM", "2026-01-15", after_mlk_day
    )
    assert one_session_stale.stale_count == 1
    assert two_sessions_stale.stale_count == 2


def test_crypto_freshness_and_future_dates():
    now = datetime(2026, 10, 23, 0, 23, tzinfo=timezone.utc)
    assert check_freshness("BTC", "2026-10-22", now).status == "FRESH"
    assert check_freshness("ETH", "2026-10-21", now).status == "STALE_FIRST"
    assert check_freshness("SOL", "2026-10-20", now).status == "BEAR_FLOOR"
    future = check_freshness("BTC", "2026-10-23", now)
    assert (future.status, future.stale_count) == ("STALE_FIRST", 1)


def test_iwm_shadow_start_date_is_opt_in_and_date_gated():
    before_start = datetime(2026, 11, 1, 13, tzinfo=timezone.utc)
    on_start = datetime(2026, 11, 2, 15, tzinfo=timezone.utc)
    assert not iwm_shadow_is_active(before_start, "")
    assert not iwm_shadow_is_active(before_start, "2026-11-02")
    assert iwm_shadow_is_active(on_start, "2026-11-02")


def test_owner_approved_iwm_shadow_activation_date_is_active():
    now = datetime(2026, 10, 25, 15, tzinfo=timezone.utc)
    assert DEFAULT_IWM_SHADOW_START_DATE == "2026-10-25"
    assert iwm_shadow_is_active(now, DEFAULT_IWM_SHADOW_START_DATE)


def test_iwm_shadow_start_date_rejects_non_iso_dates():
    now = datetime(2026, 11, 2, 15, tzinfo=timezone.utc)
    try:
        iwm_shadow_is_active(now, "11/02/2026")
    except ValueError as exc:
        assert "YYYY-MM-DD" in str(exc)
    else:
        raise AssertionError("Non-ISO IWM start date should be rejected")


def test_iwm_freshness_does_not_disable_core_signals():
    output = {"status": "OK", "signals_actionable": True}
    update_global_freshness_status(output, "IWM", "STALE_FIRST")
    assert output == {"status": "OK", "signals_actionable": True}

    update_global_freshness_status(output, "SPX", "STALE_FIRST")
    assert output == {
        "status": "PARTIAL_STALE",
        "signals_actionable": False,
    }


def test_shadow_monitor_uses_fresh_v2_records_without_main():
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        v2_history = root / "signal_history_v2.csv"
        legacy_history = root / "signal_history.csv"
        output_dir = root / "report"
        output_file = output_dir / "latest_report.csv"

        pd.DataFrame([
            {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "asset": "IWM",
                "asset_scope": "IWM_SHADOW_ONLY",
                "freshness_status": "FRESH",
                "ALRM_IWM_SHADOW_START_DATE": "",
                "ALRM_FREEZE_DAY": "",
                "PERIOD_TYPE": "HISTORICAL",
                "governance_hash": "boundary-hash",
                "production_exposure": 0.7,
                "shadow_exposure": 0.4,
                "production_signal": "RISK_ON",
                "shadow_signal": "RISK_ON",
            },
            {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "asset": "IWM",
                "asset_scope": "IWM_SHADOW_ONLY",
                "freshness_status": "STALE_FIRST",
                "ALRM_IWM_SHADOW_START_DATE": "",
                "ALRM_FREEZE_DAY": "",
                "PERIOD_TYPE": "HISTORICAL",
                "governance_hash": "boundary-hash",
                "production_exposure": None,
                "shadow_exposure": None,
                "production_signal": "MISSING",
                "shadow_signal": "MISSING",
            },
            {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "asset": "IWM",
                "asset_scope": "IWM_SHADOW_ONLY",
                "freshness_status": "BEAR_FLOOR",
                "ALRM_IWM_SHADOW_START_DATE": "",
                "ALRM_FREEZE_DAY": "",
                "PERIOD_TYPE": "HISTORICAL",
                "governance_hash": "boundary-hash",
                "production_exposure": 0.1,
                "shadow_exposure": 0.1,
                "production_signal": "RISK_OFF",
                "shadow_signal": "RISK_OFF",
            },
        ]).to_csv(v2_history, index=False)
        pd.DataFrame([{"asset": "LEGACY"}]).to_csv(
            legacy_history,
            index=False,
        )

        old_paths = (
            monitor.HISTORY_FILE,
            monitor.LEGACY_HISTORY_FILE,
            monitor.OUTPUT_DIR,
            monitor.OUTPUT_FILE,
        )
        monitor.HISTORY_FILE = v2_history
        monitor.LEGACY_HISTORY_FILE = legacy_history
        monitor.OUTPUT_DIR = output_dir
        monitor.OUTPUT_FILE = output_file
        try:
            monitor.build_report()
            report = pd.read_csv(output_file)
        finally:
            (
                monitor.HISTORY_FILE,
                monitor.LEGACY_HISTORY_FILE,
                monitor.OUTPUT_DIR,
                monitor.OUTPUT_FILE,
            ) = old_paths

        assert len(report) == 1
        row = report.iloc[0]
        assert row["asset"] == "IWM"
        assert row["asset_scope"] == "IWM_SHADOW_ONLY"
        assert row["records"] == 3
        assert row["fresh_records"] == 1
        assert row["fail_closed_records"] == 1
        assert row["bear_floor_records"] == 1
        assert row["avg_production_exposure"] == 0.7
        assert row["STALE_MONITOR_STATUS"] == "PASS"
        assert row["REPOSITORY_ACTIVITY_STATUS"] == "ACTIVE"
        assert row["governance_hash"] == "boundary-hash"
        assert row["PERIOD_TYPE"] == "HISTORICAL"


def test_shadow_monitor_writes_stale_status_then_fails():
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        history_path = root / "signal_history_v2.csv"
        output_dir = root / "report"
        output_file = output_dir / "latest_report.csv"
        pd.DataFrame([{
            "timestamp": (
                datetime.now(timezone.utc) - timedelta(days=4)
            ).isoformat(),
            "asset": "SPX",
            "freshness_status": "FRESH",
            "production_exposure": 0.5,
            "shadow_exposure": 0.4,
            "production_signal": "RISK_ON",
            "shadow_signal": "RISK_ON",
        }]).to_csv(history_path, index=False)
        old = (
            monitor.HISTORY_FILE,
            monitor.LEGACY_HISTORY_FILE,
            monitor.OUTPUT_DIR,
            monitor.OUTPUT_FILE,
        )
        monitor.HISTORY_FILE = history_path
        monitor.LEGACY_HISTORY_FILE = root / "absent.csv"
        monitor.OUTPUT_DIR = output_dir
        monitor.OUTPUT_FILE = output_file
        try:
            try:
                monitor.build_report()
            except RuntimeError as exc:
                assert "maximum allowed is 3 days" in str(exc)
            else:
                raise AssertionError("Stale monitor history must fail")
            report = pd.read_csv(output_file)
            assert report.iloc[0]["STALE_MONITOR_STATUS"] == "FAIL"
            assert report.iloc[0]["REPOSITORY_ACTIVITY_STATUS"] == "INACTIVE"
            assert report.iloc[0]["LAST_RECORD_AGE_DAYS"] > 3
        finally:
            (
                monitor.HISTORY_FILE,
                monitor.LEGACY_HISTORY_FILE,
                monitor.OUTPUT_DIR,
                monitor.OUTPUT_FILE,
            ) = old


def test_shadow_monitor_falls_back_to_legacy_history(tmp_path, monkeypatch):
    history_path = tmp_path / "signal_history.csv"
    pd.DataFrame([{
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "asset": "SPX",
        "production_exposure": 0.6,
        "shadow_exposure": 0.4,
        "production_signal": "RISK_ON",
        "shadow_signal": "RISK_OFF",
    }]).to_csv(history_path, index=False)
    output_dir = tmp_path / "report"
    monkeypatch.setattr(
        monitor,
        "HISTORY_FILE",
        tmp_path / "missing_signal_history_v2.csv",
    )
    monkeypatch.setattr(monitor, "LEGACY_HISTORY_FILE", history_path)
    monkeypatch.setattr(monitor, "OUTPUT_DIR", output_dir)
    monkeypatch.setattr(
        monitor,
        "OUTPUT_FILE",
        output_dir / "latest_report.csv",
    )

    monitor.build_report()
    report = pd.read_csv(output_dir / "latest_report.csv")

    assert len(report) == 1
    assert report.iloc[0]["asset"] == "SPX"
    assert report.iloc[0]["avg_production_exposure"] == 0.6


def test_stale_first_carries_exposure_and_withholds_signals():
    with tempfile.TemporaryDirectory() as directory:
        history = Path(directory) / "history.csv"
        pd.DataFrame([
            {
                "asset": "SPX",
                "production_exposure": 0.63,
                "shadow_exposure": 0.47,
            }
        ]).to_csv(history, index=False)
        result = stale_carry_forward("SPX", history)
        assert result["production_exposure"] == 0.63
        assert result["shadow_exposure"] == 0.47
        assert result["state"] == "STALE"
        assert result["signal_generation"] == "WITHHELD"
        assert result["production_signal"] == "MISSING"
        assert result["shadow_signal"] == "MISSING"
        assert pd.notna(result["production_exposure"])
        assert pd.notna(result["shadow_exposure"])


def test_stale_first_without_previous_exposure_fails_loudly():
    with tempfile.TemporaryDirectory() as directory:
        history = Path(directory) / "history.csv"
        try:
            stale_carry_forward("SPX", history)
        except RuntimeError as exc:
            assert "no prior signal history" in str(exc)
        else:
            raise AssertionError("Missing carry-forward exposure must fail")


def test_freeze_period_and_boundary_hash():
    before = datetime(2026, 10, 22, 19, tzinfo=timezone.utc)
    after = datetime(2026, 10, 24, 19, tzinfo=timezone.utc)
    assert classify_period(before, "2026-10-23") == "HISTORICAL"
    assert classify_period(after, "2026-10-23") == "FORWARD"
    assert classify_period(after, None) == "HISTORICAL"
    assert governance_hash(None, None) != governance_hash("2026-11-01", None)


def test_recorded_governance_boundaries_cannot_be_changed():
    with tempfile.TemporaryDirectory() as directory:
        history = Path(directory) / "history.csv"
        pd.DataFrame([{
            "ALRM_IWM_SHADOW_START_DATE": "2026-11-02",
            "ALRM_FREEZE_DAY": "2026-10-23",
        }]).to_csv(history, index=False)
        enforce_boundary_immutability(
            history, "2026-11-02", "2026-10-23"
        )
        try:
            enforce_boundary_immutability(
                history, "2026-11-03", "2026-10-23"
            )
        except RuntimeError as exc:
            assert "immutable" in str(exc)
        else:
            raise AssertionError("Recorded IWM boundary mutation must fail")


def test_v2_schema_upgrade_preserves_archive_and_fills_metadata():
    with tempfile.TemporaryDirectory() as directory:
        history = Path(directory) / "signal_history_v2.csv"
        old = pd.DataFrame([{
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "asset": "SPX",
            "production_model": "OPTION_AC_V1",
            "production_signal": "MISSING",
            "production_exposure": None,
            "shadow_model": "DMA_V1",
            "shadow_signal": "MISSING",
            "shadow_exposure": None,
            "asset_scope": "ALRM_V3",
            "as_of": "2026-10-22",
            "freshness_status": "FAIL_CLOSED",
            "stale_count": 1,
            "expected_as_of": "2026-10-23",
            "data_sha256": "data-hash",
            "runner_sha256": "code-hash",
        }])
        old.to_csv(history, index=False)
        original_bytes = history.read_bytes()
        upgrade_history_schema(history)
        archive = Path(directory) / "signal_history_v2_pre_directive.csv"
        assert archive.read_bytes() == original_bytes
        migrated = pd.read_csv(history)
        assert list(migrated.columns) == SIGNAL_HISTORY_COLUMNS
        assert migrated.iloc[0]["state"] == "STALE"
        assert migrated.iloc[0]["PERIOD_TYPE"] == "HISTORICAL"
        assert migrated.iloc[0]["ALRM_IWM_SHADOW_START_DATE"] == "UNKNOWN_PRE_SCHEMA"
        assert pd.notna(migrated.iloc[0]["production_exposure"])
        assert pd.notna(migrated.iloc[0]["shadow_exposure"])


def test_iwm_signal_history_writes_v2_and_legacy_records(monkeypatch, tmp_path):
    import signals.ALRM_SIGNAL_RUNNER as runner

    monkeypatch.setattr(runner, "LOG_DIR", tmp_path)
    monkeypatch.setattr(runner, "HISTORY_FILE", tmp_path / "signal_history_v2.csv")
    monkeypatch.setattr(
        runner, "LEGACY_HISTORY_FILE", tmp_path / "signal_history.csv"
    )
    asset_data = {
        "production_model": "OPTION_AC_V1",
        "production_signal": "RISK_ON",
        "production_exposure": 0.75,
        "shadow_model": "DMA_V1",
        "shadow_signal": "RISK_ON",
        "shadow_exposure": 0.7,
        "asset_scope": "IWM_SHADOW_ONLY",
        "as_of": "2026-10-22",
        "freshness_status": "FRESH",
        "state": "ACTIVE",
        "signal_generation": "GENERATED",
        "stale_count": 0,
        "expected_as_of": "2026-10-23",
        "data_sha256": "data-hash",
        "runner_sha256": "runner-hash",
    }
    output = {
        "assets": {"IWM": asset_data},
        "ALRM_IWM_SHADOW_START_DATE": "2026-10-23",
        "ALRM_FREEZE_DAY": None,
        "PERIOD_TYPE": "HISTORICAL",
        "governance_hash": "governance-hash",
    }

    append_signal_history("2026-10-23 12:00:00 UTC", output)

    v2 = pd.read_csv(runner.HISTORY_FILE)
    legacy = pd.read_csv(runner.LEGACY_HISTORY_FILE)
    assert list(legacy.columns) == LEGACY_SIGNAL_HISTORY_COLUMNS
    assert v2.iloc[-1]["asset"] == "IWM"
    assert v2.iloc[-1]["production_model"] == "OPTION_AC_V1"
    assert legacy.iloc[-1]["asset"] == "IWM"
    assert legacy.iloc[-1]["production_model"] == "OPTION_AC_V1"


if __name__ == "__main__":
    test_equity_staleness_thresholds_and_weekends()
    test_equity_holiday_calendar()
    test_crypto_freshness_and_future_dates()
    test_iwm_shadow_start_date_is_opt_in_and_date_gated()
    test_owner_approved_iwm_shadow_activation_date_is_active()
    test_iwm_shadow_start_date_rejects_non_iso_dates()
    test_iwm_freshness_does_not_disable_core_signals()
    test_shadow_monitor_uses_fresh_v2_records_without_main()
    test_shadow_monitor_writes_stale_status_then_fails()
    test_stale_first_carries_exposure_and_withholds_signals()
    test_stale_first_without_previous_exposure_fails_loudly()
    test_freeze_period_and_boundary_hash()
    test_recorded_governance_boundaries_cannot_be_changed()
    test_v2_schema_upgrade_preserves_archive_and_fills_metadata()
    test_iwm_signal_history_writes_v2_and_legacy_records()
    print("Freshness, stale state, boundary, and monitor tests passed.")
