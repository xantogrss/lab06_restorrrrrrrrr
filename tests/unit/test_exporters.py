import json
from pathlib import Path
import pytest
from restaurant.exceptions import MalformedRecordError
from restaurant.exporters import export_order_to_json, import_menu_from_csv
from restaurant.models import Order


def test_import_menu_from_csv_success(tmp_path: Path) -> None:
    csv_file = tmp_path / "menu.csv"
    csv_file.write_text(
        "dish_id,name,price,category\n"
        "1,Soup,95.0,main\n"
        "2,Tea,45.0,drink\n",
        encoding="utf-8",
    )

    dishes = import_menu_from_csv(csv_file)
    assert len(dishes) == 2
    assert dishes[1].name == "Tea"
    assert dishes[1].price == pytest.approx(45.0)


def test_import_menu_missing_file_raises_file_not_found(tmp_path: Path) -> None:
    missing_file = tmp_path / "does_not_exist.csv"
    with pytest.raises(FileNotFoundError):
        import_menu_from_csv(missing_file)


def test_import_menu_malformed_record_raises_custom_exception(tmp_path: Path) -> None:
    csv_file = tmp_path / "bad_menu.csv"
    csv_file.write_text(
        "dish_id,name,price,category\n"
        "1,Soup,not_a_number,main\n",
        encoding="utf-8",
    )

    with pytest.raises(MalformedRecordError) as exc_info:
        import_menu_from_csv(csv_file)

    assert exc_info.value.field == "row"
    assert exc_info.value.line == 2


def test_export_order_to_json(tmp_path: Path, sample_order: Order) -> None:
    out_file = tmp_path / "order_101.json"
    export_order_to_json(sample_order, out_file)

    assert out_file.exists()
    data = json.loads(out_file.read_text(encoding="utf-8"))
    assert data["order_id"] == 101
    assert data["total"] == pytest.approx(690.0)
    assert len(data["items"]) == 2