import pytest
from restaurant.config import get_allowed_categories, validate_category
from restaurant.exceptions import InvalidCategoryError


def test_default_allowed_categories(monkeypatch) -> None:
    monkeypatch.delenv("RESTAURANT_ALLOWED_CATEGORIES", raising=False)
    categories = get_allowed_categories()
    assert "main" in categories
    assert "dessert" in categories


def test_custom_allowed_categories_via_monkeypatch(monkeypatch) -> None:
    monkeypatch.setenv("RESTAURANT_ALLOWED_CATEGORIES", "soup, grill, drinks ")
    assert validate_category("GRILL") == "grill"
    with pytest.raises(InvalidCategoryError, match="not allowed"):
        validate_category("sushi")