import asyncio
from collections.abc import AsyncIterator, Sequence
from dataclasses import dataclass, field
from datetime import datetime

from trading_framework.core.enums.timeframe import Timeframe
from trading_framework.core.enums.venue import Venue
from trading_framework.core.models.instrument import Instrument
from trading_framework.data.contracts.market_data_provider import MarketDataProvider
from trading_framework.data.contracts.types import RawProviderRecord
from trading_framework.data.providers.mt5.config import Mt5Config, Mt5InstrumentConfig
from trading_framework.data.providers.mt5.terminal import Mt5Terminal, Mt5TerminalClient


class Mt5ProviderError(Exception):
    """Raised when MT5 terminal operations fail."""


@dataclass(slots=True)
class Mt5MarketDataProvider(MarketDataProvider):
    config: Mt5Config
    terminal: Mt5Terminal = field(default_factory=Mt5TerminalClient)
    _connected: bool = field(default=False, init=False)
    _live_poll_interval_seconds: float = 1.0

    @property
    def venue(self) -> Venue:
        return Venue.MT5

    def supports(self, instrument: Instrument, timeframe: Timeframe) -> bool:
        if instrument.venue is not Venue.MT5:
            return False
        entry = self.config.find_entry(instrument)
        return entry is not None and entry.timeframe == timeframe

    async def fetch_raw(
        self,
        instrument: Instrument,
        timeframe: Timeframe,
        start: datetime,
        end: datetime,
    ) -> Sequence[RawProviderRecord]:
        entry = self._require_entry(instrument, timeframe)
        await self._ensure_connected()
        bars = await asyncio.to_thread(
            self.terminal.copy_rates_range,
            entry.broker_symbol,
            timeframe,
            start,
            end,
        )
        return [self._with_metadata(bar, entry) for bar in bars]

    async def stream_raw(
        self,
        instrument: Instrument,
        timeframe: Timeframe,
    ) -> AsyncIterator[RawProviderRecord]:
        entry = self._require_entry(instrument, timeframe)
        await self._ensure_connected()
        last_time: int | None = None

        while True:
            bars = await asyncio.to_thread(
                self.terminal.copy_rates_from_pos,
                entry.broker_symbol,
                timeframe,
                0,
                1,
            )
            if bars:
                bar = self._with_metadata(bars[-1], entry)
                bar_time = int(bar["time"])
                if bar_time != last_time:
                    last_time = bar_time
                    yield bar
            await asyncio.sleep(self._live_poll_interval_seconds)

    async def connect(self) -> None:
        await self._ensure_connected()

    async def disconnect(self) -> None:
        if self._connected:
            await asyncio.to_thread(self.terminal.shutdown)
            self._connected = False

    async def _ensure_connected(self) -> None:
        if self._connected:
            return

        account = self.config.account
        initialized = await asyncio.to_thread(
            self.terminal.initialize, account.terminal_path
        )
        if not initialized:
            raise Mt5ProviderError(
                self._format_error("MT5 terminal initialization failed")
            )

        if account.use_login:
            await self._login(account.login, account.resolve_password(), account.server)
        elif not self._has_active_session():
            raise Mt5ProviderError(
                self._format_error(
                    "MT5 has no active session. Log in via the terminal GUI or set "
                    "account.use_login: true in config/mt5.yaml"
                )
            )

        self._connected = True

    async def _login(self, login: int, password: str, server: str) -> None:
        logged_in = await asyncio.to_thread(
            self.terminal.login, login, password, server
        )
        if not logged_in:
            raise Mt5ProviderError(self._format_error("MT5 login failed"))

    def _has_active_session(self) -> bool:
        info = self.terminal.account_info()
        return info is not None

    def _format_error(self, message: str) -> str:
        code, description = self.terminal.last_error()
        if code == 0 and not description:
            return message
        return f"{message} (mt5 error {code}: {description})"

    def _require_entry(
        self, instrument: Instrument, timeframe: Timeframe
    ) -> Mt5InstrumentConfig:
        entry = self.config.find_entry(instrument)
        if entry is None or entry.timeframe != timeframe:
            msg = (
                f"Instrument {instrument.symbol!r} / {timeframe.value!r} "
                "is not configured for MT5"
            )
            raise Mt5ProviderError(msg)
        return entry

    @staticmethod
    def _with_metadata(
        bar: dict[str, object], entry: Mt5InstrumentConfig
    ) -> RawProviderRecord:
        return {
            **bar,
            "symbol": entry.symbol,
            "mt5_symbol": entry.broker_symbol,
        }
