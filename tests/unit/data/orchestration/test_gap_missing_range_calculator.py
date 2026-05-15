from datetime import UTC, datetime

from trading_framework.core.enums.asset import AssetClass
from trading_framework.core.enums.instrument import InstrumentType
from trading_framework.core.enums.timeframe import Timeframe
from trading_framework.core.enums.venue import Venue
from trading_framework.core.models.instrument import Instrument
from trading_framework.data.orchestration.gap_missing_range_calculator import (
    GapMissingRangeCalculator,
)


def _ts(day: int) -> datetime:
    return datetime(2024, 1, day, tzinfo=UTC)


def _instrument() -> Instrument:
    return Instrument(
        symbol="EURUSD",
        asset_class=AssetClass.FOREX,
        instrument_type=InstrumentType.SPOT,
        venue=Venue.OANDA,
    )


class TestGapMissingRangeCalculator:
    def test_returns_full_range_when_nothing_covered(self) -> None:
        calculator = GapMissingRangeCalculator()
        requested = (_ts(1), _ts(5))

        missing = calculator.compute_missing_ranges(
            _instrument(), Timeframe.H1, requested, []
        )

        assert missing == [requested]

    def test_returns_empty_when_fully_covered(self) -> None:
        calculator = GapMissingRangeCalculator()
        requested = (_ts(1), _ts(5))
        covered = [(_ts(1), _ts(5))]

        missing = calculator.compute_missing_ranges(
            _instrument(), Timeframe.H1, requested, covered
        )

        assert missing == []

    def test_returns_leading_and_trailing_gaps(self) -> None:
        calculator = GapMissingRangeCalculator()
        requested = (_ts(1), _ts(10))
        covered = [(_ts(4), _ts(6))]

        missing = calculator.compute_missing_ranges(
            _instrument(), Timeframe.H1, requested, covered
        )

        assert missing == [(_ts(1), _ts(4)), (_ts(6), _ts(10))]
