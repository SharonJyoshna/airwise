"""Input validation and normalisation for the advice request."""

from collections.abc import Iterable
from dataclasses import asdict, dataclass
from typing import Any

from app.constants import COMMUTES, COOKING_FUELS, HOME_TYPES, VULNERABLE_GROUPS
from app.exceptions import ValidationError

MAX_CITY_LENGTH = 80
MIN_CITY_LENGTH = 2


@dataclass(frozen=True)
class Profile:
    """A validated description of the household."""

    city: str
    home: str
    fuel: str
    commute: str
    groups: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["groups"] = list(self.groups)
        return data


def _choice(value: object, allowed: Iterable[str], default: str) -> str:
    """Return the value if it is allowed, otherwise the default."""
    text = str(value or "").strip().lower()
    return text if text in allowed else default


def parse_profile(payload: object) -> Profile:
    """Validate a raw JSON payload and return a clean Profile."""
    if not isinstance(payload, dict):
        raise ValidationError("Send a JSON object.")
    city = str(payload.get("city", "")).strip()[:MAX_CITY_LENGTH]
    if len(city) < MIN_CITY_LENGTH:
        raise ValidationError("Enter a city name.")
    raw_groups = payload.get("groups")
    groups = tuple(g for g in raw_groups if g in VULNERABLE_GROUPS) if isinstance(raw_groups, list) else ()
    return Profile(
        city=city,
        home=_choice(payload.get("home"), HOME_TYPES, HOME_TYPES[0]),
        fuel=_choice(payload.get("fuel"), COOKING_FUELS, COOKING_FUELS[0]),
        commute=_choice(payload.get("commute"), COMMUTES, COMMUTES[0]),
        groups=groups,
    )
