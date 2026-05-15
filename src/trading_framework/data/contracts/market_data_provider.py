from collections.abc import AsyncIterator, Sequence
from datetime import datetime
from typing import Protocol

from trading_framework.core.enums.timeframe import Timeframe
from trading_framework.core.enums.venue import Venue
from trading_framework.core.models.instrument import Instrument
from trading_framework.data.contracts.types import RawProviderRecord


class MarketDataProvider(Protocol):
    """Contract for an external source (e.g. Binance, Rithmic, MT5)."""

    @property
    def venue(self) -> Venue: ...

    def supports(self, instrument: Instrument, timeframe: Timeframe) -> bool: ...

    async def fetch_raw(
        self,
        instrument: Instrument,
        timeframe: Timeframe,
        start: datetime,
        end: datetime,
    ) -> Sequence[RawProviderRecord]:
        """Fetch provider-native records for [start, end). No storage or normalize."""
        ...

    async def stream_raw(
        self,
        instrument: Instrument,
        timeframe: Timeframe,
    ) -> AsyncIterator[RawProviderRecord]:
        """Stream provider-native records. No storage or normalization."""
        ...
