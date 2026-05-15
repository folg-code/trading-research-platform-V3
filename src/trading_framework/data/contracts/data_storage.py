from collections.abc import Sequence
from datetime import datetime
from typing import Protocol

from trading_framework.core.enums.timeframe import Timeframe
from trading_framework.core.models.candle import Candle
from trading_framework.core.models.instrument import Instrument
from trading_framework.data.contracts.types import DateRange


class DataStorage(Protocol):
    async def find_covered_ranges(
        self,
        instrument: Instrument,
        timeframe: Timeframe,
        start: datetime,
        end: datetime,
    ) -> Sequence[DateRange]:
        """Return cached sub-ranges within [start, end). Must be provider-agnostic."""
        ...

    async def load_candles(
        self,
        instrument: Instrument,
        timeframe: Timeframe,
        start: datetime,
        end: datetime,
    ) -> Sequence[Candle]:
        """Load persisted normalized candles for [start, end)."""
        ...

    async def save_candles(
        self,
        instrument: Instrument,
        timeframe: Timeframe,
        candles: Sequence[Candle],
    ) -> None:
        """Persist normalized candles. Must not call external providers."""
        ...
