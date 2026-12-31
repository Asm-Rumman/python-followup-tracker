import pytest

from followup.models import ValidationError, validate_case_fields


def test_clean_fields():
    assert validate_case_fields("  Household   A ", "Teknaf", "HIGH") == ("Household A", "Teknaf", "high")


@pytest.mark.parametrize("name,village,priority", [
    ("", "Teknaf", "high"),
    ("A", "", "high"),
    ("A", "Teknaf", "urgent"),
    ("A", "Teknaf", ""),
])
def test_invalid_fields(name, village, priority):
    with pytest.raises(ValidationError):
        validate_case_fields(name, village, priority)
