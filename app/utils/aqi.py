"""AQI helpers."""

from app.constants import AQI_BANDS, AQI_TOP_BAND


def aqi_band(aqi: float) -> str:
    """Return the health label for a US AQI value."""
    for upper, label in AQI_BANDS:
        if aqi <= upper:
            return label
    return AQI_TOP_BAND
