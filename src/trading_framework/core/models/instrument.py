from dataclasses import dataclass

from trading_framework.core.enums.asset import AssetClass
from trading_framework.core.enums.instrument import InstrumentType
from trading_framework.core.enums.venue import Venue


@dataclass(slots=True, frozen=True)
class Instrument:
    symbol: str

    asset_class: AssetClass
    instrument_type: InstrumentType

    venue: Venue
