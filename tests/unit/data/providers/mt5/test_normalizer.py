from datetime import UTC, datetime

from trading_framework.core.enums.asset import AssetClass
from trading_framework.core.enums.instrument import InstrumentType
from trading_framework.core.enums.timeframe import Timeframe
from trading_framework.core.enums.venue import Venue
from trading_framework.core.models.instrument import Instrument
from trading_framework.data.providers.mt5.normalizer import Mt5DataNormalizer


def _instrument() -> Instrument:
    return Instrument(
        symbol="EURUSD",
        asset_class=AssetClass.FOREX,
        instrument_type=InstrumentType.SPOT,
        venue=Venue.MT5,
    )


def test_normalizes_mt5_bar_to_candle() -> None:
    normalizer = Mt5DataNormalizer()
    records = [
        {
            "time": int(datetime(2024, 1, 1, 12, tzinfo=UTC).timestamp()),
            "open": 1.1,
            "high": 1.2,
            "low": 1.0,
            "close": 1.15,
            "tick_volume": 50.0,
            "real_volume": 0.0,
        }
    ]

    candles = normalizer.normalize(_instrument(), Timeframe.H1, records)

    assert len(candles) == 1
    assert candles[0].close == 1.15
    assert candles[0].timestamp.tzinfo is not None
