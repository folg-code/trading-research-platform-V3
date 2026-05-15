from collections.abc import Sequence
from typing import Protocol

from trading_framework.core.enums.timeframe import Timeframe
from trading_framework.core.models.instrument import Instrument
from trading_framework.data.contracts.types import DateRange


class MissingRangeCalculator(Protocol):
    def compute_missing_ranges(
        self,
        instrument: Instrument,
        timeframe: Timeframe,
        requested: DateRange,
        covered: Sequence[DateRange],
    ) -> Sequence[DateRange]:
        """Return fetch gaps within requested range, excluding non-trading periods."""
        ...
