from collections.abc import Sequence

from trading_framework.core.enums.timeframe import Timeframe
from trading_framework.core.models.instrument import Instrument
from trading_framework.data.contracts.types import DateRange


class GapMissingRangeCalculator:
    """Compute fetch gaps as simple interval differences (no trading calendar)."""

    def compute_missing_ranges(
        self,
        instrument: Instrument,
        timeframe: Timeframe,
        requested: DateRange,
        covered: Sequence[DateRange],
    ) -> Sequence[DateRange]:
        del instrument, timeframe  # calendar-aware calculators may use these later

        start, end = requested
        if start >= end:
            return []

        missing: list[DateRange] = []
        cursor = start

        for range_start, range_end in sorted(covered):
            if range_end <= cursor:
                continue
            if range_start > cursor:
                missing.append((cursor, min(range_start, end)))
            cursor = max(cursor, range_end)
            if cursor >= end:
                return [(s, e) for s, e in missing if s < e]

        if cursor < end:
            missing.append((cursor, end))

        return [(s, e) for s, e in missing if s < e]
