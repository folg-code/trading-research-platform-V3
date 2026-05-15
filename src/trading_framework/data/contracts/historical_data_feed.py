from collections.abc import Sequence
from datetime import datetime
from typing import Protocol

from trading_framework.core.enums.timeframe import Timeframe
from trading_framework.core.models.candle import Candle
from trading_framework.core.models.instrument import Instrument


class HistoricalDataFeed(Protocol):
    """Public interface for strategy, backtest, and research.

    Implementations delegate to DataManager for orchestration.
    """

    async def get_candles(
        self,
        instrument: Instrument,
        timeframe: Timeframe,
        start: datetime,
        end: datetime,
    ) -> Sequence[Candle]:
        """Return merged normalized candles for [start, end), ascending by timestamp."""
        ...
