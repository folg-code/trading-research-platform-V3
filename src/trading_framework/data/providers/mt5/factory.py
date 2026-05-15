from pathlib import Path

from trading_framework.data.contracts.data_manager import DataManager
from trading_framework.data.contracts.data_storage import DataStorage
from trading_framework.data.contracts.historical_data_feed import HistoricalDataFeed
from trading_framework.data.contracts.missing_range_calculator import (
    MissingRangeCalculator,
)
from trading_framework.data.orchestration.feeds import OrchestratedHistoricalDataFeed
from trading_framework.data.orchestration.gap_missing_range_calculator import (
    GapMissingRangeCalculator,
)
from trading_framework.data.orchestration.pipeline_data_manager import (
    PipelineDataManager,
)
from trading_framework.data.providers.mt5.config import Mt5Config, load_mt5_config
from trading_framework.data.providers.mt5.normalizer import Mt5DataNormalizer
from trading_framework.data.providers.mt5.provider import Mt5MarketDataProvider
from trading_framework.data.providers.mt5.validator import Mt5DataValidator


def build_mt5_pipeline(
    config: Mt5Config,
    storage: DataStorage,
    *,
    missing_range_calculator: MissingRangeCalculator | None = None,
) -> tuple[PipelineDataManager, HistoricalDataFeed, Mt5MarketDataProvider]:
    provider = Mt5MarketDataProvider(config=config)
    manager = PipelineDataManager(
        storage=storage,
        missing_range_calculator=missing_range_calculator
        or GapMissingRangeCalculator(),
        providers=[provider],
        validator=Mt5DataValidator(),
        normalizer=Mt5DataNormalizer(),
    )
    feed = OrchestratedHistoricalDataFeed(manager=manager)
    return manager, feed, provider


def build_mt5_pipeline_from_path(
    config_path: Path | str,
    storage: DataStorage,
    *,
    missing_range_calculator: MissingRangeCalculator | None = None,
) -> tuple[DataManager, HistoricalDataFeed, Mt5MarketDataProvider]:
    return build_mt5_pipeline(
        load_mt5_config(config_path),
        storage,
        missing_range_calculator=missing_range_calculator,
    )
