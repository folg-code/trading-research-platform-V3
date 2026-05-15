from collections.abc import Sequence
from typing import Protocol

from trading_framework.core.enums.timeframe import Timeframe
from trading_framework.core.models.instrument import Instrument
from trading_framework.data.contracts.types import RawProviderRecord


class DataValidator(Protocol):
    def validate_raw(
        self,
        instrument: Instrument,
        timeframe: Timeframe,
        records: Sequence[RawProviderRecord],
    ) -> Sequence[RawProviderRecord]:
        """Validate raw provider records. Must not fetch external data."""
        ...
