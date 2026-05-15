import asyncio
import os
from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from trading_framework.data.providers.mt5.config import (
    Mt5Config,
    Mt5InstrumentConfig,
    load_mt5_config,
)
from trading_framework.data.providers.mt5.provider import Mt5MarketDataProvider


def mt5_config_path() -> Path:
    return Path(os.environ.get("MT5_CONFIG_PATH", "config/mt5.yaml"))


def require_mt5_integration() -> None:
    if os.environ.get("RUN_MT5_INTEGRATION") != "1":
        pytest.skip("Set RUN_MT5_INTEGRATION=1 to run MT5 integration tests")

    pytest.importorskip("MetaTrader5")

    config_path = mt5_config_path()
    if not config_path.is_file():
        pytest.skip(f"MT5 config not found: {config_path}")

    config = load_mt5_config(config_path)
    if config.account.use_login:
        try:
            config.account.resolve_password()
        except ValueError as exc:
            pytest.skip(str(exc))


@pytest.fixture(scope="session")
def mt5_config() -> Mt5Config:
    require_mt5_integration()
    return load_mt5_config(mt5_config_path())


@pytest.fixture(scope="session")
def mt5_instrument_entry(mt5_config: Mt5Config) -> Mt5InstrumentConfig:
    if not mt5_config.instruments:
        pytest.skip("No instruments configured in MT5 config")
    return mt5_config.instruments[0]


@pytest.fixture(scope="session")
def mt5_historical_range(
    mt5_instrument_entry: Mt5InstrumentConfig,
) -> tuple[datetime, datetime]:
    end = mt5_instrument_entry.end or datetime.now(tz=UTC)
    start = mt5_instrument_entry.start or (end - timedelta(days=7))
    if start >= end:
        pytest.skip("Invalid start/end range in MT5 config")
    return start, end


@pytest.fixture(scope="session")
def mt5_provider(mt5_config: Mt5Config) -> Iterator[Mt5MarketDataProvider]:
    """Single MT5 session for the whole integration test run."""
    require_mt5_integration()
    provider = Mt5MarketDataProvider(config=mt5_config)
    asyncio.run(provider.connect())
    yield provider
    asyncio.run(provider.disconnect())
