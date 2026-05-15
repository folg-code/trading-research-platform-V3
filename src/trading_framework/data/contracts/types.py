from collections.abc import Mapping
from datetime import datetime
from typing import TypeAlias

RawProviderRecord: TypeAlias = Mapping[str, object]
DateRange: TypeAlias = tuple[datetime, datetime]
