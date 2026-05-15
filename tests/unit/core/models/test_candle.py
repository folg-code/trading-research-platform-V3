from dataclasses import FrozenInstanceError
from datetime import UTC, datetime
from typing import cast

import pytest

from trading_framework.core.models.candle import Candle


def _ts() -> datetime:
    return datetime(2024, 1, 15, 12, 0, tzinfo=UTC)


def _candle(
    *,
    timestamp: datetime | None = None,
    open: float = 100.0,
    high: float = 105.0,
    low: float = 95.0,
    close: float = 102.0,
    volume: float = 1_000.0,
) -> Candle:
    return Candle(
        timestamp=timestamp or _ts(),
        open=open,
        high=high,
        low=low,
        close=close,
        volume=volume,
    )


class TestCandleValid:
    def test_creates_with_valid_ohlcv(self) -> None:
        candle = _candle()

        assert candle.timestamp == _ts()
        assert candle.open == 100.0
        assert candle.high == 105.0
        assert candle.low == 95.0
        assert candle.close == 102.0
        assert candle.volume == 1_000.0

    def test_flat_candle_high_equals_low(self) -> None:
        candle = _candle(open=100.0, high=100.0, low=100.0, close=100.0)

        assert candle.open == candle.high == candle.low == candle.close

    def test_zero_volume_is_allowed(self) -> None:
        candle = _candle(volume=0.0)

        assert candle.volume == 0.0

    @pytest.mark.parametrize(
        ("open_", "close"),
        [
            (95.0, 102.0),
            (105.0, 102.0),
            (95.0, 95.0),
            (105.0, 105.0),
        ],
    )
    def test_open_close_at_boundaries(self, open_: float, close: float) -> None:
        candle = _candle(open=open_, close=close)

        assert candle.open == open_
        assert candle.close == close


class TestCandleValidation:
    @pytest.mark.parametrize(
        ("field", "value", "match"),
        [
            ("timestamp", datetime(2024, 1, 15, 12, 0), "timezone-aware"),
            ("high", 90.0, "high must be >= low"),
            ("open", 90.0, "open out of range"),
            ("open", 110.0, "open out of range"),
            ("close", 90.0, "close out of range"),
            ("close", 110.0, "close out of range"),
            ("volume", -1.0, "volume must be >= 0"),
        ],
    )
    def test_invalid_field_raises(self, field: str, value: object, match: str) -> None:
        with pytest.raises(ValueError, match=match):
            match field:
                case "timestamp":
                    _candle(timestamp=cast(datetime, value))
                case "high":
                    _candle(high=cast(float, value))
                case "open":
                    _candle(open=cast(float, value))
                case "close":
                    _candle(close=cast(float, value))
                case "volume":
                    _candle(volume=cast(float, value))
                case _:
                    pytest.fail(f"unexpected field: {field}")


class TestCandleImmutability:
    def test_is_frozen(self) -> None:
        candle = _candle()

        with pytest.raises(FrozenInstanceError):
            candle.close = 99.0  # type: ignore[misc]

    def test_equality(self) -> None:
        assert _candle() == _candle()
