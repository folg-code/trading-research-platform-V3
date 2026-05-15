from typing import Protocol

from trading_framework.core.enums.timeframe import Timeframe
from trading_framework.core.enums.venue import Venue
from trading_framework.core.models.instrument import Instrument
from trading_framework.data.contracts.provider_historical_feed import (
    ProviderHistoricalFeed,
)
from trading_framework.data.contracts.provider_live_feed import ProviderLiveFeed


class MarketDataProvider(Protocol):
    """External data source. Must not perform storage or run the full pipeline."""

    @property
    def venue(self) -> Venue: ...

    def supports(self, instrument: Instrument, timeframe: Timeframe) -> bool: ...

    @property
    def historical(self) -> ProviderHistoricalFeed: ...

    @property
    def live(self) -> ProviderLiveFeed: ...
