import asyncio
from datetime import UTC, datetime
from typing import Any

import pytest

from trading_framework.core.enums.asset import AssetClass
from trading_framework.core.enums.instrument import InstrumentType
from trading_framework.core.enums.timeframe import Timeframe
from trading_framework.core.enums.venue import Venue
from trading_framework.core.models.instrument import Instrument
from trading_framework.data.providers.mt5.config import (
    Mt5AccountConfig,
    Mt5Config,
    Mt5InstrumentConfig,
)
from trading_framework.data.providers.mt5.provider import (
    Mt5MarketDataProvider,
    Mt5ProviderError,
)


def _instrument() -> Instrument:
    return Instrument(
        symbol="EURUSD",
        asset_class=AssetClass.FOREX,
        instrument_type=InstrumentType.SPOT,
        venue=Venue.MT5,
    )


def _config() -> Mt5Config:
    return Mt5Config(
        account=Mt5AccountConfig(login=1, server="demo"),
        instruments=[
            Mt5InstrumentConfig(
                symbol="EURUSD",
                asset_class=AssetClass.FOREX,
                instrument_type=InstrumentType.SPOT,
                timeframe=Timeframe.H1,
            )
        ],
    )


class FakeTerminal:
    def __init__(
        self,
        bars: list[dict[str, Any]] | None = None,
        *,
        account_ready: bool = True,
    ) -> None:
        self.bars = bars or [
            {
                "time": int(datetime(2024, 1, 1, tzinfo=UTC).timestamp()),
                "open": 1.0,
                "high": 1.1,
                "low": 0.9,
                "close": 1.05,
                "tick_volume": 10.0,
                "spread": 1,
                "real_volume": 0.0,
            }
        ]
        self.initialize_calls = 0
        self.login_calls = 0
        self.shutdown_calls = 0
        self.account_ready = account_ready
        self.range_calls: list[tuple[str, Timeframe, datetime, datetime]] = []

    def initialize(self, path: str | None = None) -> bool:
        del path
        self.initialize_calls += 1
        return True

    def login(self, login: int, password: str, server: str) -> bool:
        del login, password, server
        self.login_calls += 1
        return True

    def shutdown(self) -> None:
        self.shutdown_calls += 1

    def last_error(self) -> tuple[int, str]:
        return (0, "")

    def account_info(self) -> dict[str, Any] | None:
        if not self.account_ready:
            return None
        return {"login": 1, "server": "demo"}

    def copy_rates_range(
        self,
        symbol: str,
        timeframe: Timeframe,
        start: datetime,
        end: datetime,
    ) -> list[dict[str, Any]]:
        self.range_calls.append((symbol, timeframe, start, end))
        return self.bars

    def copy_rates_from_pos(
        self,
        symbol: str,
        timeframe: Timeframe,
        start_pos: int,
        count: int,
    ) -> list[dict[str, Any]]:
        del symbol, timeframe, start_pos, count
        return self.bars


class TestMt5MarketDataProvider:
    def test_supports_configured_instrument(self) -> None:
        provider = Mt5MarketDataProvider(config=_config(), terminal=FakeTerminal())

        assert provider.supports(_instrument(), Timeframe.H1) is True
        assert provider.supports(_instrument(), Timeframe.M5) is False

    def test_fetch_raw_uses_existing_session_without_login(self) -> None:
        terminal = FakeTerminal()
        provider = Mt5MarketDataProvider(config=_config(), terminal=terminal)

        records = asyncio.run(
            provider.fetch_raw(
                _instrument(),
                Timeframe.H1,
                datetime(2024, 1, 1, tzinfo=UTC),
                datetime(2024, 1, 2, tzinfo=UTC),
            )
        )

        assert terminal.initialize_calls == 1
        assert terminal.login_calls == 0
        assert len(records) == 1

    def test_fetch_raw_calls_login_when_enabled(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        config = Mt5Config(
            account=Mt5AccountConfig(login=1, server="demo", use_login=True),
            instruments=_config().instruments,
        )
        terminal = FakeTerminal()
        provider = Mt5MarketDataProvider(config=config, terminal=terminal)
        monkeypatch.setenv("MT5_PASSWORD", "secret")

        asyncio.run(
            provider.fetch_raw(
                _instrument(),
                Timeframe.H1,
                datetime(2024, 1, 1, tzinfo=UTC),
                datetime(2024, 1, 2, tzinfo=UTC),
            )
        )

        assert terminal.login_calls == 1

    def test_connect_fails_without_session_when_login_disabled(self) -> None:
        terminal = FakeTerminal(account_ready=False)
        provider = Mt5MarketDataProvider(config=_config(), terminal=terminal)

        with pytest.raises(Mt5ProviderError, match="no active session"):
            asyncio.run(provider.connect())

    def test_fetch_raw_raises_for_unconfigured_instrument(self) -> None:
        provider = Mt5MarketDataProvider(config=_config(), terminal=FakeTerminal())
        other = Instrument(
            symbol="GBPUSD",
            asset_class=AssetClass.FOREX,
            instrument_type=InstrumentType.SPOT,
            venue=Venue.MT5,
        )

        with pytest.raises(Mt5ProviderError):
            asyncio.run(
                provider.fetch_raw(
                    other,
                    Timeframe.H1,
                    datetime(2024, 1, 1, tzinfo=UTC),
                    datetime(2024, 1, 2, tzinfo=UTC),
                )
            )
