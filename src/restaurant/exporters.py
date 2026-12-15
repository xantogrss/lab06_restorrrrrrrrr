import csv
import json
from pathlib import Path
from restaurant.exceptions import MalformedRecordError
from restaurant.models import Dish, Order


def import_menu_from_csv(csv_path: Path) -> list[Dish]:
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"CSV file not found: {path}")

    dishes: list[Dish] = []
    with path.open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        required_fields = {"dish_id", "name", "price"}
        if not reader.fieldnames or not required_fields.issubset(set(reader.fieldnames)):
            raise MalformedRecordError(
                "CSV header is missing required columns",
                field="header",
                line=1,
            )

        for row_num, row in enumerate(reader, start=2):
            try:
                if row is None or any(key is None for key in row):
                    raise ValueError("Row contains extra unmapped columns")

                dish_id_raw = (row.get("dish_id") or "").strip()
                name_raw = (row.get("name") or "").strip()
                price_raw = (row.get("price") or "").strip()
                category_raw = (row.get("category") or "main").strip()

                if not dish_id_raw or not name_raw or not price_raw:
                    raise ValueError("Missing required field value")

                dish_id = int(dish_id_raw)
                price = float(price_raw)
                dishes.append(
                    Dish(
                        dish_id=dish_id,
                        name=name_raw,
                        price=price,
                        category=category_raw or "main",
                    )
                )
            except (ValueError, TypeError) as exc:
                raise MalformedRecordError(
                    f"Malformed record at line {row_num}: {exc}",
                    field="row",
                    line=row_num,
                ) from exc

    return dishes


def import_order_from_csv(csv_path: Path, menu: dict[int, Dish]) -> Order:
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"CSV file not found: {path}")

    with path.open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        required_fields = {"order_id", "dish_id", "quantity"}
        if not reader.fieldnames or not required_fields.issubset(set(reader.fieldnames)):
            raise MalformedRecordError(
                "Order CSV header is missing required columns",
                field="header",
                line=1,
            )

        order: Order | None = None
        for row_num, row in enumerate(reader, start=2):
            try:
                if row is None or any(key is None for key in row):
                    raise ValueError("Row contains extra unmapped columns")

                order_id_raw = (row.get("order_id") or "").strip()
                dish_id_raw = (row.get("dish_id") or "").strip()
                qty_raw = (row.get("quantity") or "").strip()

                if not order_id_raw or not dish_id_raw or not qty_raw:
                    raise ValueError("Missing required order field")

                order_id = int(order_id_raw)
                dish_id = int(dish_id_raw)
                quantity = int(qty_raw)

                if dish_id not in menu:
                    raise ValueError(f"Unknown dish_id: {dish_id}")

                if order is None:
                    order = Order(order_id=order_id)
                elif order.order_id != order_id:
                    raise ValueError("Inconsistent order_id in CSV rows")

                order.add_dish(menu[dish_id], quantity=quantity)
            except (ValueError, TypeError) as exc:
                raise MalformedRecordError(
                    f"Malformed order record at line {row_num}: {exc}",
                    field="row",
                    line=row_num,
                ) from exc

        if order is None:
            raise MalformedRecordError("Order CSV contains no records", field="row", line=2)
        return order


def export_order_to_json(order: Order, output_path: Path) -> Path:
    path = Path(output_path)
    payload = {
        "order_id": order.order_id,
        "status": order.status,
        "total": order.total,
        "items": [
            {
                "dish_id": item.dish.dish_id,
                "name": item.dish.name,
                "category": item.dish.category,
                "unit_price": item.dish.price,
                "quantity": item.quantity,
                "subtotal": item.subtotal,
            }
            for item in order.items
        ],
    }
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return path