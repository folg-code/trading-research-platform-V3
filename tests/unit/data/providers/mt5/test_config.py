from datetime import UTC, datetime
from pathlib import Path

import pytest

from trading_framework.core.enums.asset import AssetClass
from trading_framework.core.enums.timeframe import Timeframe
from trading_framework.core.enums.venue import Venue
from trading_framework.data.providers.mt5.config import load_mt5_config


def test_loads_example_config() -> None:
    config_path = Path("config/mt5.example.yaml")
    config = load_mt5_config(config_path)

    assert config.account.login == 12345678
    assert config.account.server == "YourBroker-Demo"
    assert len(config.instruments) == 2

    eurusd = config.instruments[0]
    assert eurusd.symbol == "EURUSD"
    assert eurusd.timeframe is Timeframe.H1
    assert eurusd.start == datetime(2024, 1, 1, tzinfo=UTC)

    instrument = eurusd.to_instrument()
    assert instrument.venue is Venue.MT5
    assert instrument.asset_class is AssetClass.FOREX


def test_resolve_password_from_env(monkeypatch: pytest.MonkeyPatch) -> None:
    config = load_mt5_config(Path("config/mt5.example.yaml"))
    monkeypatch.setenv("MT5_PASSWORD", "secret")

    assert config.account.resolve_password() == "secret"


def test_resolve_password_raises_when_missing(monkeypatch):
    monkeypatch.delenv("MT5_PASSWORD", raising=False)

    config = load_mt5_config(Path("config/mt5.example.yaml"))

    with pytest.raises(ValueError, match="MT5_PASSWORD"):
        config.account.resolve_password()
