from pathlib import Path
import pytest
from restaurant.config import validate_category
from restaurant.exporters import import_menu_from_csv


@pytest.mark.integration
def test_csv_import_and_category_validation_pipeline(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("RESTAURANT_ALLOWED_CATEGORIES", "main, drink")
    csv_file = tmp_path / "menu.csv"
    csv_file.write_text(
        "dish_id,name,price,category\n"
        "10,Caesar Salad,180.0,main\n"
        "11,Lemonade,65.0,drink\n",
        encoding="utf-8",
    )

    dishes = import_menu_from_csv(csv_file)
    validated_categories = [validate_category(d.category) for d in dishes]

    assert len(dishes) == 2
    assert validated_categories == ["main", "drink"]