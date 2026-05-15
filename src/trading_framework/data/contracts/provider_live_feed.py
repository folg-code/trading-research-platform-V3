from collections.abc import AsyncIterator
from typing import Protocol

from trading_framework.core.enums.timeframe import Timeframe
from trading_framework.core.models.instrument import Instrument
from trading_framework.data.contracts.types import RawProviderRecord


class ProviderLiveFeed(Protocol):
    async def stream_raw(
        self,
        instrument: Instrument,
        timeframe: Timeframe,
    ) -> AsyncIterator[RawProviderRecord]:
        """Stream provider-native records as they arrive from an external source."""
        ...
