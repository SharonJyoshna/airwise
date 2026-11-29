"""Allowed values for user input and AQI band thresholds."""

HOME_TYPES = ("apartment", "house")
COOKING_FUELS = ("lpg", "induction", "electric", "firewood")
COMMUTES = ("bus", "metro", "car", "bike", "walk", "work-from-home")
VULNERABLE_GROUPS = ("alone", "children", "elderly", "asthma", "pregnant")

# (upper AQI bound, label) following the US EPA scale
AQI_BANDS = (
    (50, "Good"),
    (100, "Moderate"),
    (150, "Unhealthy for sensitive groups"),
    (200, "Unhealthy"),
    (300, "Very unhealthy"),
)
AQI_TOP_BAND = "Hazardous"
