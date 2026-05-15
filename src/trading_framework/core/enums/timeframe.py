from enum import StrEnum


class Timeframe(StrEnum):
    S1 = "1s"

    M1 = "1m"
    M5 = "5m"
    M15 = "15m"

    H1 = "1h"
    H4 = "4h"

    D1 = "1d"
    W1 = "1w"
