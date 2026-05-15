from collections.abc import Sequence

from trading_framework.core.enums.timeframe import Timeframe
from trading_framework.core.models.instrument import Instrument
from trading_framework.data.contracts.types import RawProviderRecord

_REQUIRED_KEYS = ("time", "open", "high", "low", "close")


class Mt5DataValidator:
    def validate_raw(
        self,
        instrument: Instrument,
        timeframe: Timeframe,
        records: Sequence[RawProviderRecord],
    ) -> Sequence[RawProviderRecord]:
        del instrument, timeframe
        for index, record in enumerate(records):
            missing = [key for key in _REQUIRED_KEYS if key not in record]
            if missing:
                msg = f"MT5 record at index {index} missing keys: {missing}"
                raise ValueError(msg)
        return records
