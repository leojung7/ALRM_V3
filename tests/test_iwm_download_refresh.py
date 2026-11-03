import pandas as pd

from data import update_market_data


def _bars(days, missing_close_days=()):
    index = pd.to_datetime(days)
    values = range(100, 100 + len(days))
    closes = [
        float("nan") if day in missing_close_days else value
        for day, value in zip(days, values)
    ]
    return pd.DataFrame(
        {
            "Open": values,
            "High": [value + 1 for value in values],
            "Low": [value - 1 for value in values],
            "Close": closes,
            "Volume": [1000] * len(days),
        },
        index=index,
    )


def test_iwm_download_appends_newer_short_window_bars(
    tmp_path,
    monkeypatch,
):
    calls = []

    def fake_download(ticker, **kwargs):
        assert ticker == "IWM"
        calls.append(kwargs["period"])
        if kwargs["period"] == "max" or len(calls) == 2:
            return _bars(
                ["2026-10-29", "2026-10-30", "2026-11-02"],
                missing_close_days={"2026-11-02"},
            )
        return _bars([
            "2026-10-29",
            "2026-10-30",
            "2026-11-02",
        ])

    monkeypatch.setattr(update_market_data, "ROOT", tmp_path)
    monkeypatch.setattr(update_market_data.yf, "download", fake_download)
    monkeypatch.setattr(update_market_data.time, "sleep", lambda _seconds: None)

    update_market_data.download_ticker("IWM", "raw_iwm.csv")

    result = pd.read_csv(tmp_path / "raw_iwm.csv")
    assert calls == ["max", "5d", "5d"]
    assert result["Date"].tolist() == [
        "2026-10-29",
        "2026-10-30",
        "2026-11-02",
    ]
    assert result["Close"].iloc[-1] == 102


def test_iwm_keeps_last_valid_history_when_terminal_close_stays_missing(
    tmp_path,
    monkeypatch,
    capsys,
):
    calls = []

    def fake_download(ticker, **kwargs):
        assert ticker == "IWM"
        calls.append(kwargs["period"])
        return _bars(
            ["2026-10-29", "2026-10-30", "2026-11-02"],
            missing_close_days={"2026-11-02"},
        )

    monkeypatch.setattr(update_market_data, "ROOT", tmp_path)
    monkeypatch.setattr(update_market_data.yf, "download", fake_download)
    monkeypatch.setattr(update_market_data.time, "sleep", lambda _seconds: None)

    update_market_data.download_ticker("IWM", "raw_iwm.csv")

    result = pd.read_csv(tmp_path / "raw_iwm.csv")
    assert calls == ["max", "5d", "5d", "5d"]
    assert result["Date"].tolist() == ["2026-10-29", "2026-10-30"]
    assert "incomplete 2026-11-02 bar" in capsys.readouterr().err


def test_other_tickers_do_not_make_short_window_refresh(
    tmp_path,
    monkeypatch,
):
    calls = []

    def fake_download(ticker, **kwargs):
        calls.append((ticker, kwargs["period"]))
        return _bars(["2026-10-29", "2026-10-30"])

    monkeypatch.setattr(update_market_data, "ROOT", tmp_path)
    monkeypatch.setattr(update_market_data.yf, "download", fake_download)

    update_market_data.download_ticker("^GSPC", "raw_spx.csv")

    assert calls == [("^GSPC", "max")]
