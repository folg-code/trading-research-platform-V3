import asyncio
from collections.abc import AsyncIterator, Sequence
from datetime import UTC, datetime, timedelta

import pytest

from trading_framework.core.enums.asset import AssetClass
from trading_framework.core.enums.instrument import InstrumentType
from trading_framework.core.enums.timeframe import Timeframe
from trading_framework.core.enums.venue import Venue
from trading_framework.core.models.candle import Candle
from trading_framework.core.models.instrument import Instrument
from trading_framework.data.contracts.types import DateRange, RawProviderRecord
from trading_framework.data.orchestration.errors import ProviderNotFoundError
from trading_framework.data.orchestration.feeds import (
    OrchestratedHistoricalDataFeed,
    OrchestratedLiveDataFeed,
)
from trading_framework.data.orchestration.gap_missing_range_calculator import (
    GapMissingRangeCalculator,
)
from trading_framework.data.orchestration.pipeline_data_manager import (
    PipelineDataManager,
)


def _ts(day: int, hour: int = 0) -> datetime:
    return datetime(2024, 1, day, hour, tzinfo=UTC)


def _instrument(venue: Venue = Venue.OANDA) -> Instrument:
    return Instrument(
        symbol="EURUSD",
        asset_class=AssetClass.FOREX,
        instrument_type=InstrumentType.SPOT,
        venue=venue,
    )


def _candle(day: int, hour: int = 0, close: float = 1.0) -> Candle:
    return Candle(
        timestamp=_ts(day, hour),
        open=close,
        high=close + 0.1,
        low=close - 0.1,
        close=close,
        volume=100.0,
    )


class InMemoryStorage:
    def __init__(self) -> None:
        self._candles: list[Candle] = []
        self._covered: list[DateRange] = []

    async def find_covered_ranges(
        self,
        instrument: Instrument,
        timeframe: Timeframe,
        start: datetime,
        end: datetime,
    ) -> Sequence[DateRange]:
        del instrument, timeframe
        return [
            (max(range_start, start), min(range_end, end))
            for range_start, range_end in self._covered
            if range_start < end and range_end > start
        ]

    async def load_candles(
        self,
        instrument: Instrument,
        timeframe: Timeframe,
        start: datetime,
        end: datetime,
    ) -> Sequence[Candle]:
        del instrument, timeframe
        return [c for c in self._candles if start <= c.timestamp < end]

    async def save_candles(
        self,
        instrument: Instrument,
        timeframe: Timeframe,
        candles: Sequence[Candle],
    ) -> None:
        del instrument, timeframe
        self._candles.extend(candles)
        if candles:
            self._covered.append(
                (
                    min(candle.timestamp for candle in candles),
                    max(candle.timestamp for candle in candles) + timedelta(hours=1),
                )
            )


class PassthroughValidator:
    def validate_raw(
        self,
        instrument: Instrument,
        timeframe: Timeframe,
        records: Sequence[RawProviderRecord],
    ) -> Sequence[RawProviderRecord]:
        del instrument, timeframe
        return records


class FixedNormalizer:
    def __init__(self, candles: Sequence[Candle]) -> None:
        self._candles = list(candles)

    def normalize(
        self,
        instrument: Instrument,
        timeframe: Timeframe,
        records: Sequence[RawProviderRecord],
    ) -> Sequence[Candle]:
        del instrument, timeframe, records
        return list(self._candles)


class FakeProvider:
    def __init__(self, venue: Venue) -> None:
        self._venue = venue
        self.fetch_calls: list[DateRange] = []
        self.stream_calls = 0

    @property
    def venue(self) -> Venue:
        return self._venue

    def supports(self, instrument: Instrument, timeframe: Timeframe) -> bool:
        del timeframe
        return instrument.venue == self._venue

    async def fetch_raw(
        self,
        instrument: Instrument,
        timeframe: Timeframe,
        start: datetime,
        end: datetime,
    ) -> Sequence[RawProviderRecord]:
        del instrument, timeframe
        self.fetch_calls.append((start, end))
        return [{"start": start, "end": end}]

    async def stream_raw(
        self,
        instrument: Instrument,
        timeframe: Timeframe,
    ) -> AsyncIterator[RawProviderRecord]:
        del instrument, timeframe
        self.stream_calls += 1
        yield {"tick": 1}


def _build_manager(
    storage: InMemoryStorage,
    provider: FakeProvider,
    normalizer: FixedNormalizer,
) -> PipelineDataManager:
    return PipelineDataManager(
        storage=storage,
        missing_range_calculator=GapMissingRangeCalculator(),
        providers=[provider],
        validator=PassthroughValidator(),
        normalizer=normalizer,
    )


class TestPipelineDataManagerHistorical:
    def test_returns_empty_for_invalid_range(self) -> None:
        manager = _build_manager(
            InMemoryStorage(), FakeProvider(Venue.OANDA), FixedNormalizer([])
        )

        result = asyncio.run(
            manager.get_historical_candles(
                _instrument(), Timeframe.H1, _ts(10), _ts(10)
            )
        )

        assert result == []

    def test_cache_hit_skips_provider_fetch(self) -> None:
        storage = InMemoryStorage()
        storage._candles = [_candle(5), _candle(6)]
        storage._covered = [(_ts(5), _ts(7))]
        provider = FakeProvider(Venue.OANDA)
        manager = _build_manager(storage, provider, FixedNormalizer([]))

        result = asyncio.run(
            manager.get_historical_candles(_instrument(), Timeframe.H1, _ts(5), _ts(7))
        )

        assert len(result) == 2
        assert provider.fetch_calls == []

    def test_fetches_when_storage_is_empty(self) -> None:
        storage = InMemoryStorage()
        provider = FakeProvider(Venue.OANDA)
        new_candles = [_candle(1), _candle(2)]
        manager = _build_manager(storage, provider, FixedNormalizer(new_candles))

        result = asyncio.run(
            manager.get_historical_candles(_instrument(), Timeframe.H1, _ts(1), _ts(3))
        )

        assert provider.fetch_calls == [(_ts(1), _ts(3))]
        assert result == new_candles

    def test_fetches_gap_with_partial_cache(self) -> None:
        storage = InMemoryStorage()
        storage._candles = [_candle(10), _candle(11)]
        storage._covered = [(_ts(10), _ts(12))]
        provider = FakeProvider(Venue.OANDA)
        gap_candles = [_candle(1), _candle(2)]
        manager = _build_manager(storage, provider, FixedNormalizer(gap_candles))

        result = asyncio.run(
            manager.get_historical_candles(_instrument(), Timeframe.H1, _ts(1), _ts(12))
        )

        assert len(provider.fetch_calls) >= 1
        assert all(call[0] < _ts(10) for call in provider.fetch_calls)
        assert len(result) == 4
        assert result == sorted(result, key=lambda candle: candle.timestamp)

    def test_raises_when_no_provider_matches(self) -> None:
        manager = _build_manager(
            InMemoryStorage(),
            FakeProvider(Venue.BINANCE),
            FixedNormalizer([]),
        )

        with pytest.raises(ProviderNotFoundError):
            asyncio.run(
                manager.get_historical_candles(
                    _instrument(venue=Venue.OANDA),
                    Timeframe.H1,
                    _ts(1),
                    _ts(2),
                )
            )


class TestPipelineDataManagerLive:
    def test_streams_normalized_candles(self) -> None:
        provider = FakeProvider(Venue.OANDA)
        manager = _build_manager(
            InMemoryStorage(), provider, FixedNormalizer([_candle(1)])
        )

        async def collect() -> list[Candle]:
            candles: list[Candle] = []
            async for candle in manager.stream_live_candles(
                _instrument(), Timeframe.M1
            ):
                candles.append(candle)
            return candles

        result = asyncio.run(collect())

        assert provider.stream_calls == 1
        assert result == [_candle(1)]


class TestOrchestratedFeeds:
    def test_historical_feed_delegates_to_manager(self) -> None:
        storage = InMemoryStorage()
        storage._candles = [_candle(3)]
        manager = _build_manager(
            storage, FakeProvider(Venue.OANDA), FixedNormalizer([])
        )
        feed = OrchestratedHistoricalDataFeed(manager=manager)

        result = asyncio.run(
            feed.get_candles(_instrument(), Timeframe.H1, _ts(3), _ts(4))
        )

        assert result == [_candle(3)]

    def test_live_feed_delegates_to_manager(self) -> None:
        manager = _build_manager(
            InMemoryStorage(),
            FakeProvider(Venue.OANDA),
            FixedNormalizer([_candle(2)]),
        )
        feed = OrchestratedLiveDataFeed(manager=manager)

        async def collect() -> list[Candle]:
            return [
                candle
                async for candle in feed.stream_candles(_instrument(), Timeframe.M1)
            ]

        result = asyncio.run(collect())
        assert result == [_candle(2)]
