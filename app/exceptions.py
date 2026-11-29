"""Domain-specific errors so routes can map them to HTTP responses."""


class ValidationError(ValueError):
    """User input failed validation."""


class CityNotFoundError(LookupError):
    """No air-quality data could be found for the requested city."""
