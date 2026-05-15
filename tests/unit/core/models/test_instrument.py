from dataclasses import FrozenInstanceError

import pytest

from trading_framework.core.enums.asset import AssetClass
from trading_framework.core.enums.instrument import InstrumentType
from trading_framework.core.enums.venue import Venue
from trading_framework.core.models.instrument import Instrument


def _instrument(
    *,
    symbol: str = "EURUSD",
    asset_class: AssetClass = AssetClass.FOREX,
    instrument_type: InstrumentType = InstrumentType.SPOT,
    venue: Venue = Venue.OANDA,
) -> Instrument:
    return Instrument(
        symbol=symbol,
        asset_class=asset_class,
        instrument_type=instrument_type,
        venue=venue,
    )


class TestInstrumentValid:
    def test_creates_with_valid_fields(self) -> None:
        instrument = _instrument()

        assert instrument.symbol == "EURUSD"
        assert instrument.asset_class is AssetClass.FOREX
        assert instrument.instrument_type is InstrumentType.SPOT
        assert instrument.venue is Venue.OANDA

    @pytest.mark.parametrize(
        ("symbol", "asset_class", "instrument_type", "venue"),
        [
            ("BTCUSDT", AssetClass.CRYPTO, InstrumentType.SPOT, Venue.BINANCE),
            ("AAPL", AssetClass.EQUITY, InstrumentType.STOCK, Venue.NASDAQ),
            ("ES", AssetClass.INDEX, InstrumentType.FUTURES, Venue.CME),
            ("XAUUSD", AssetClass.METAL, InstrumentType.CFD, Venue.IC_MARKETS),
        ],
    )
    def test_accepts_enum_combinations(
        self,
        symbol: str,
        asset_class: AssetClass,
        instrument_type: InstrumentType,
        venue: Venue,
    ) -> None:
        instrument = _instrument(
            symbol=symbol,
            asset_class=asset_class,
            instrument_type=instrument_type,
            venue=venue,
        )

        assert instrument.symbol == symbol
        assert instrument.asset_class is asset_class
        assert instrument.instrument_type is instrument_type
        assert instrument.venue is venue


class TestInstrumentImmutability:
    def test_is_frozen(self) -> None:
        instrument = _instrument()

        with pytest.raises(FrozenInstanceError):
            instrument.symbol = "GBPUSD"  # type: ignore[misc]

    def test_equality(self) -> None:
        assert _instrument() == _instrument()

    def test_inequality_when_symbol_differs(self) -> None:
        assert _instrument(symbol="EURUSD") != _instrument(symbol="GBPUSD")
