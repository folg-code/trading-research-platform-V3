from collections.abc import Sequence
from datetime import datetime
from typing import Protocol

from trading_framework.core.enums.timeframe import Timeframe
from trading_framework.core.models.instrument import Instrument
from trading_framework.data.contracts.types import RawProviderRecord


class ProviderHistoricalFeed(Protocol):
    async def fetch_raw(
        self,
        instrument: Instrument,
        timeframe: Timeframe,
        start: datetime,
        end: datetime,
    ) -> Sequence[RawProviderRecord]:
        """Fetch provider-native records for [start, end) from an external source."""
        ...
