from trading_framework.core.enums.timeframe import Timeframe

try:
    import MetaTrader5 as mt5
except ImportError:  # pragma: no cover - optional dependency
    mt5 = None  # type: ignore[assignment]


_TIMEFRAME_TO_MT5: dict[Timeframe, int] = {
    Timeframe.M1: 1,
    Timeframe.M5: 5,
    Timeframe.M15: 15,
    Timeframe.H1: 60,
    Timeframe.H4: 240,
    Timeframe.D1: 1440,
    Timeframe.W1: 10080,
}


def to_mt5_timeframe(timeframe: Timeframe) -> int:
    if mt5 is not None:
        mapping = {
            Timeframe.M1: mt5.TIMEFRAME_M1,
            Timeframe.M5: mt5.TIMEFRAME_M5,
            Timeframe.M15: mt5.TIMEFRAME_M15,
            Timeframe.H1: mt5.TIMEFRAME_H1,
            Timeframe.H4: mt5.TIMEFRAME_H4,
            Timeframe.D1: mt5.TIMEFRAME_D1,
            Timeframe.W1: mt5.TIMEFRAME_W1,
        }
        if timeframe in mapping:
            return mapping[timeframe]

    if timeframe not in _TIMEFRAME_TO_MT5 and timeframe != Timeframe.S1:
        msg = f"Unsupported timeframe for MT5: {timeframe.value!r}"
        raise ValueError(msg)

    if timeframe == Timeframe.S1:
        if mt5 is None:
            msg = "TIMEFRAME_S1 requires MetaTrader5 package"
            raise ValueError(msg)
        return mt5.TIMEFRAME_S1

    return _TIMEFRAME_TO_MT5[timeframe]
