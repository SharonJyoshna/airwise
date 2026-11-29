import pytest

from app.exceptions import ValidationError
from app.schemas import parse_profile


def test_rejects_non_dict():
    with pytest.raises(ValidationError):
        parse_profile("nope")


def test_rejects_short_city():
    with pytest.raises(ValidationError):
        parse_profile({"city": " a "})


def test_unknown_values_fall_back_to_defaults():
    p = parse_profile({"city": "Delhi", "home": "<script>", "fuel": "coal", "commute": None})
    assert (p.home, p.fuel, p.commute) == ("apartment", "lpg", "bus")


def test_filters_groups_and_trims_city():
    p = parse_profile({"city": "  " + "x" * 200, "groups": ["children", "evil"]})
    assert p.groups == ("children",) and len(p.city) == 80


def test_groups_must_be_list():
    assert parse_profile({"city": "Delhi", "groups": "children"}).groups == ()


def test_accepts_alone_group():
    profile = parse_profile({"city": "Delhi", "groups": ["alone", "asthma"]})
    assert profile.groups == ("alone", "asthma")
