import asyncio

import pytest

from trading_framework.data.providers.mt5.normalizer import Mt5DataNormalizer
from trading_framework.data.providers.mt5.validator import Mt5DataValidator

pytestmark = pytest.mark.integration


class TestMt5LiveConnection:
    def test_session_is_connected(self, mt5_provider) -> None:
        assert mt5_provider._connected is True

    def test_account_info_available(self, mt5_provider) -> None:
        info = mt5_provider.terminal.account_info()
        assert info is not None
        assert "login" in info
        assert "server" in info

    def test_fetch_raw_returns_bars(
        self,
        mt5_provider,
        mt5_instrument_entry,
        mt5_historical_range,
    ) -> None:
        instrument = mt5_instrument_entry.to_instrument()
        start, end = mt5_historical_range

        records = asyncio.run(
            mt5_provider.fetch_raw(
                instrument,
                mt5_instrument_entry.timeframe,
                start,
                end,
            )
        )

        assert records, "Expected at least one MT5 bar"
        first = records[0]
        assert first["symbol"] == mt5_instrument_entry.symbol
        assert first["mt5_symbol"] == mt5_instrument_entry.broker_symbol
        for key in ("time", "open", "high", "low", "close"):
            assert key in first

    def test_fetch_raw_normalizes_to_valid_candles(
        self,
        mt5_provider,
        mt5_instrument_entry,
        mt5_historical_range,
    ) -> None:
        instrument = mt5_instrument_entry.to_instrument()
        timeframe = mt5_instrument_entry.timeframe
        start, end = mt5_historical_range
        validator = Mt5DataValidator()
        normalizer = Mt5DataNormalizer()

        raw = asyncio.run(mt5_provider.fetch_raw(instrument, timeframe, start, end))
        validated = validator.validate_raw(instrument, timeframe, raw)
        candles = normalizer.normalize(instrument, timeframe, validated)

        assert candles
        assert all(candle.low <= candle.open <= candle.high for candle in candles)
        assert all(candle.low <= candle.close <= candle.high for candle in candles)
        assert candles == sorted(candles, key=lambda candle: candle.timestamp)

    def test_supports_configured_instrument(
        self, mt5_provider, mt5_instrument_entry
    ) -> None:
        instrument = mt5_instrument_entry.to_instrument()
        assert mt5_provider.supports(instrument, mt5_instrument_entry.timeframe)
