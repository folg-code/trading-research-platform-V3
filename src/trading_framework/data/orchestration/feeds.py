from collections.abc import AsyncIterator, Sequence
from dataclasses import dataclass
from datetime import datetime

from trading_framework.core.enums.timeframe import Timeframe
from trading_framework.core.models.candle import Candle
from trading_framework.core.models.instrument import Instrument
from trading_framework.data.contracts.data_manager import DataManager


@dataclass(slots=True, frozen=True)
class OrchestratedHistoricalDataFeed:
    manager: DataManager

    async def get_candles(
        self,
        instrument: Instrument,
        timeframe: Timeframe,
        start: datetime,
        end: datetime,
    ) -> Sequence[Candle]:
        return await self.manager.get_historical_candles(
            instrument, timeframe, start, end
        )


@dataclass(slots=True, frozen=True)
class OrchestratedLiveDataFeed:
    manager: DataManager

    async def stream_candles(
        self,
        instrument: Instrument,
        timeframe: Timeframe,
    ) -> AsyncIterator[Candle]:
        async for candle in self.manager.stream_live_candles(instrument, timeframe):
            yield candle
