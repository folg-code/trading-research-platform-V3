from collections.abc import AsyncIterator, Sequence
from dataclasses import dataclass
from datetime import datetime

from trading_framework.core.enums.timeframe import Timeframe
from trading_framework.core.models.candle import Candle
from trading_framework.core.models.instrument import Instrument
from trading_framework.data.contracts.data_normalizer import DataNormalizer
from trading_framework.data.contracts.data_storage import DataStorage
from trading_framework.data.contracts.data_validator import DataValidator
from trading_framework.data.contracts.market_data_provider import MarketDataProvider
from trading_framework.data.contracts.missing_range_calculator import (
    MissingRangeCalculator,
)
from trading_framework.data.contracts.types import DateRange, RawProviderRecord
from trading_framework.data.orchestration.errors import ProviderNotFoundError


@dataclass(slots=True)
class PipelineDataManager:
    storage: DataStorage
    missing_range_calculator: MissingRangeCalculator
    providers: Sequence[MarketDataProvider]
    validator: DataValidator
    normalizer: DataNormalizer

    async def get_historical_candles(
        self,
        instrument: Instrument,
        timeframe: Timeframe,
        start: datetime,
        end: datetime,
    ) -> Sequence[Candle]:
        if start >= end:
            return []

        requested: DateRange = (start, end)
        covered = await self.storage.find_covered_ranges(
            instrument, timeframe, start, end
        )
        missing = self.missing_range_calculator.compute_missing_ranges(
            instrument, timeframe, requested, covered
        )

        provider = self._resolve_provider(instrument, timeframe)
        for range_start, range_end in missing:
            await self._ingest_historical_range(
                provider, instrument, timeframe, range_start, range_end
            )

        candles = await self.storage.load_candles(instrument, timeframe, start, end)
        return sorted(candles, key=lambda candle: candle.timestamp)

    async def stream_live_candles(
        self,
        instrument: Instrument,
        timeframe: Timeframe,
    ) -> AsyncIterator[Candle]:
        provider = self._resolve_provider(instrument, timeframe)
        async for raw_record in provider.stream_raw(instrument, timeframe):
            for candle in self._process_raw(instrument, timeframe, [raw_record]):
                yield candle

    async def _ingest_historical_range(
        self,
        provider: MarketDataProvider,
        instrument: Instrument,
        timeframe: Timeframe,
        start: datetime,
        end: datetime,
    ) -> None:
        raw = await provider.fetch_raw(instrument, timeframe, start, end)
        candles = self._process_raw(instrument, timeframe, raw)
        if candles:
            await self.storage.save_candles(instrument, timeframe, candles)

    def _process_raw(
        self,
        instrument: Instrument,
        timeframe: Timeframe,
        records: Sequence[RawProviderRecord],
    ) -> list[Candle]:
        if not records:
            return []

        validated = self.validator.validate_raw(instrument, timeframe, records)
        return list(self.normalizer.normalize(instrument, timeframe, validated))

    def _resolve_provider(
        self, instrument: Instrument, timeframe: Timeframe
    ) -> MarketDataProvider:
        for provider in self.providers:
            if provider.venue == instrument.venue and provider.supports(
                instrument, timeframe
            ):
                return provider

        raise ProviderNotFoundError(
            f"No provider for {instrument.symbol!r} on {instrument.venue.value!r} "
            f"with timeframe {timeframe.value!r}"
        )
