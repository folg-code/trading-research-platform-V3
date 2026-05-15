from collections.abc import AsyncIterator
from typing import Protocol

from trading_framework.core.enums.timeframe import Timeframe
from trading_framework.core.models.candle import Candle
from trading_framework.core.models.instrument import Instrument


class LiveDataFeed(Protocol):
    """Public interface for strategy, backtest, and research.

    Implementations delegate to DataManager for orchestration.
    """

    async def stream_candles(
        self,
        instrument: Instrument,
        timeframe: Timeframe,
    ) -> AsyncIterator[Candle]:
        """Yield normalized candles as they become available."""
        ...
