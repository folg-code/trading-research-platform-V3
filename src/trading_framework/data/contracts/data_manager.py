from collections.abc import AsyncIterator, Sequence
from datetime import datetime
from typing import Protocol

from trading_framework.core.enums.timeframe import Timeframe
from trading_framework.core.models.candle import Candle
from trading_framework.core.models.instrument import Instrument


class DataManager(Protocol):
    """Orchestrates storage, missing ranges, provider fetch, validation, normalize."""

    async def get_historical_candles(
        self,
        instrument: Instrument,
        timeframe: Timeframe,
        start: datetime,
        end: datetime,
    ) -> Sequence[Candle]:
        """Run the full historical retrieval pipeline for [start, end)."""
        ...

    async def stream_live_candles(
        self,
        instrument: Instrument,
        timeframe: Timeframe,
    ) -> AsyncIterator[Candle]:
        """Run the live pipeline and yield normalized candles."""
        ...
