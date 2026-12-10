"""The system detail contract and type-aware extraction."""

from dataclasses import dataclass
from typing import Any

from .api import ApiError
from .const import SUPPORTED_TYPES


def object_at(value):
    return value if isinstance(value, dict) else {}


@dataclass(frozen=True)
class System:
    """Preserve nullable readings and tolerate fields added to v1."""

    id: int
    type: str
    payload: dict[str, Any]

    @classmethod
    def parse(cls, raw):
        if not isinstance(raw, dict) or type(raw.get("id")) is not int:
            raise ApiError()
        if raw.get("type") not in SUPPORTED_TYPES:
            return None
        return cls(raw["id"], raw["type"], raw)

    def value(self, path):
        value = self.payload
        for key in path.split("."):
            value = object_at(value).get(key)
        if (
            self.type == "btos"
            and path in {"live.temperature_tank", "live.temperature_pump", "live.temperature_return"}
            and value == 0
        ):
            return None
        return value

    @property
    def active_btos(self):
        return self.type == "btos" and self.value("live.current_window") in (2, 4)

