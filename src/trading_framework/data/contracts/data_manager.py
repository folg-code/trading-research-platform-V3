from typing import Protocol

from trading_framework.data.contracts.historical_data_feed import HistoricalDataFeed
from trading_framework.data.contracts.live_data_feed import LiveDataFeed


class DataManager(Protocol):
    """Orchestrates cache, provider fetch, validation, normalization, and merge."""

    @property
    def historical(self) -> HistoricalDataFeed: ...

    @property
    def live(self) -> LiveDataFeed: ...
