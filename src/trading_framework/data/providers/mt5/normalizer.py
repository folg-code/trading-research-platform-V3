from collections.abc import Sequence
from datetime import UTC, datetime

from trading_framework.core.enums.timeframe import Timeframe
from trading_framework.core.models.candle import Candle
from trading_framework.core.models.instrument import Instrument
from trading_framework.data.contracts.types import RawProviderRecord


class Mt5DataNormalizer:
    def normalize(
        self,
        instrument: Instrument,
        timeframe: Timeframe,
        records: Sequence[RawProviderRecord],
    ) -> Sequence[Candle]:
        del instrument, timeframe
        return [self._to_candle(record) for record in records]

    def _to_candle(self, record: RawProviderRecord) -> Candle:
        timestamp = datetime.fromtimestamp(int(record["time"]), tz=UTC)
        volume = float(record.get("real_volume") or record.get("tick_volume") or 0)
        return Candle(
            timestamp=timestamp,
            open=float(record["open"]),
            high=float(record["high"]),
            low=float(record["low"]),
            close=float(record["close"]),
            volume=volume,
        )
