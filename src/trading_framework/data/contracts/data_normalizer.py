from collections.abc import Sequence
from typing import Protocol

from trading_framework.core.enums.timeframe import Timeframe
from trading_framework.core.models.candle import Candle
from trading_framework.core.models.instrument import Instrument
from trading_framework.data.contracts.types import RawProviderRecord


class DataNormalizer(Protocol):
    def normalize(
        self,
        instrument: Instrument,
        timeframe: Timeframe,
        records: Sequence[RawProviderRecord],
    ) -> Sequence[Candle]:
        """Convert provider-native records into the unified internal candle schema."""
        ...
