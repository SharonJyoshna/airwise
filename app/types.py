"""Shared type definitions for data passed between layers."""

from typing import TypedDict


class Air(TypedDict):
    """Live air-quality reading for one place."""

    place: str
    aqi: int
    pm25: float


class ImpactItem(TypedDict):
    """Explains the direct effect of one recommended choice."""

    choice: str
    effect: str


class Plan(TypedDict, total=False):
    """Personalised plan returned to the client."""

    summary: str
    daily_routine: list[str]
    indoor_hacks: list[str]
    sustainable_alternatives: list[str]
    impact: list[ImpactItem]
    source: str
    place: str
    aqi: int
    pm25: float
    band: str
