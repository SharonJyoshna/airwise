import pytest

from app.utils.aqi import aqi_band


@pytest.mark.parametrize(
    "value,label",
    [
        (0, "Good"),
        (50, "Good"),
        (51, "Moderate"),
        (120, "Unhealthy for sensitive groups"),
        (180, "Unhealthy"),
        (250, "Very unhealthy"),
        (301, "Hazardous"),
    ],
)
def test_aqi_band(value, label):
    assert aqi_band(value) == label
