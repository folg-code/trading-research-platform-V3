from enum import StrEnum


class InstrumentType(StrEnum):
    SPOT = "spot"

    CFD = "cfd"

    FUTURES = "futures"
    PERPETUAL = "perpetual"
    OPTION = "option"

    STOCK = "stock"
    ETF = "etf"

    INDEX = "index"
