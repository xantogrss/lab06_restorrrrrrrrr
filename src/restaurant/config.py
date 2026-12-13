import os

DEFAULT_CATEGORIES: tuple[str, ...] = (
    "appetizer",
    "main",
    "dessert",
    "drink",
)


def get_allowed_categories() -> list[str]:
    raw = os.getenv("RESTAURANT_ALLOWED_CATEGORIES", "")
    if not raw.strip():
        return list(DEFAULT_CATEGORIES)
    categories = [part.strip().lower() for part in raw.split(",") if part.strip()]
    return categories if categories else list(DEFAULT_CATEGORIES)


def validate_category(category: str) -> str:
    normalized = category.strip().lower()
    allowed = get_allowed_categories()
    if normalized not in allowed:
        raise ValueError(f"Category '{category}' is not allowed")
    return normalized