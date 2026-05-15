from collections.abc import Sequence
from datetime import datetime
from typing import Any, Protocol

from trading_framework.core.enums.timeframe import Timeframe
from trading_framework.data.providers.mt5.timeframe import to_mt5_timeframe

Mt5Error = tuple[int, str]


class Mt5Terminal(Protocol):
    def initialize(self, path: str | None = None) -> bool: ...

    def login(self, login: int, password: str, server: str) -> bool: ...

    def shutdown(self) -> None: ...

    def last_error(self) -> Mt5Error: ...

    def account_info(self) -> dict[str, Any] | None: ...

    def copy_rates_range(
        self,
        symbol: str,
        timeframe: Timeframe,
        start: datetime,
        end: datetime,
    ) -> Sequence[dict[str, Any]]: ...

    def copy_rates_from_pos(
        self,
        symbol: str,
        timeframe: Timeframe,
        start_pos: int,
        count: int,
    ) -> Sequence[dict[str, Any]]: ...


class Mt5TerminalClient:
    def initialize(self, path: str | None = None) -> bool:
        import MetaTrader5 as mt5

        self._mt5 = mt5
        return bool(mt5.initialize(path=path) if path else mt5.initialize())

    def login(self, login: int, password: str, server: str) -> bool:
        return bool(self._mt5.login(login=login, password=password, server=server))

    def shutdown(self) -> None:
        self._mt5.shutdown()

    def last_error(self) -> Mt5Error:
        code, description = self._mt5.last_error()
        return int(code), str(description)

    def account_info(self) -> dict[str, Any] | None:
        info = self._mt5.account_info()
        if info is None:
            return None
        return dict(info._asdict())

    def copy_rates_range(
        self,
        symbol: str,
        timeframe: Timeframe,
        start: datetime,
        end: datetime,
    ) -> Sequence[dict[str, Any]]:
        rates = self._mt5.copy_rates_range(
            symbol,
            to_mt5_timeframe(timeframe),
            start,
            end,
        )
        if rates is None:
            return []
        return [self._bar_to_dict(bar) for bar in rates]

    def copy_rates_from_pos(
        self,
        symbol: str,
        timeframe: Timeframe,
        start_pos: int,
        count: int,
    ) -> Sequence[dict[str, Any]]:
        rates = self._mt5.copy_rates_from_pos(
            symbol,
            to_mt5_timeframe(timeframe),
            start_pos,
            count,
        )
        if rates is None:
            return []
        return [self._bar_to_dict(bar) for bar in rates]

    @staticmethod
    def _bar_to_dict(bar: Any) -> dict[str, Any]:
        return {
            "time": int(bar["time"]),
            "open": float(bar["open"]),
            "high": float(bar["high"]),
            "low": float(bar["low"]),
            "close": float(bar["close"]),
            "tick_volume": float(bar["tick_volume"]),
            "spread": int(bar["spread"]),
            "real_volume": float(bar["real_volume"]),
        }
