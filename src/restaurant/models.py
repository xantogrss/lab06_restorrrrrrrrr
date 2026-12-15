from dataclasses import dataclass, field


ALLOWED_ORDER_STATUSES: tuple[str, ...] = (
    "new",
    "paid",
    "payment_failed",
    "cancelled",
    "completed",
)


@dataclass(frozen=True, slots=True)
class Dish:
    dish_id: int
    name: str
    price: float
    category: str = "main"

    def __post_init__(self) -> None:
        if isinstance(self.dish_id, bool) or not isinstance(self.dish_id, int) or self.dish_id <= 0:
            raise ValueError("dish_id must be a positive integer")
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("Dish name must not be empty")
        if isinstance(self.price, bool) or not isinstance(self.price, (int, float)):
            raise ValueError("Dish price must be a number")
        if self.price <= 0:
            raise ValueError("Dish price must be positive")
        if not isinstance(self.category, str) or not self.category.strip():
            raise ValueError("Dish category must not be empty")


@dataclass(slots=True)
class OrderItem:
    dish: Dish
    quantity: int = 1

    def __post_init__(self) -> None:
        if not isinstance(self.dish, Dish):
            raise ValueError("dish must be a Dish instance")
        if isinstance(self.quantity, bool) or not isinstance(self.quantity, int):
            raise ValueError("Quantity must be an integer")
        if self.quantity <= 0:
            raise ValueError("Quantity must be positive")

    @property
    def subtotal(self) -> float:
        return self.dish.price * self.quantity


@dataclass
class Order:
    order_id: int
    items: list[OrderItem] = field(default_factory=list)
    status: str = "new"

    def __post_init__(self) -> None:
        if isinstance(self.order_id, bool) or not isinstance(self.order_id, int) or self.order_id <= 0:
            raise ValueError("order_id must be a positive integer")
        if self.status not in ALLOWED_ORDER_STATUSES:
            raise ValueError(f"Invalid order status: {self.status}")

    def add_item(self, item: OrderItem) -> None:
        if not isinstance(item, OrderItem):
            raise ValueError("item must be an OrderItem instance")
        self.add_dish(item.dish, quantity=item.quantity)

    def add_dish(self, dish: Dish, quantity: int = 1) -> None:
        if not isinstance(dish, Dish):
            raise ValueError("dish must be a Dish instance")
        if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity <= 0:
            raise ValueError("Quantity must be positive")

        for item in self.items:
            if item.dish.dish_id == dish.dish_id:
                item.quantity += quantity
                return
        self.items.append(OrderItem(dish=dish, quantity=quantity))

    def remove_dish(self, dish_id: int) -> bool:
        before = len(self.items)
        self.items = [item for item in self.items if item.dish.dish_id != dish_id]
        return len(self.items) < before

    @property
    def is_empty(self) -> bool:
        return len(self.items) == 0

    @property
    def total(self) -> float:
        return sum((item.subtotal for item in self.items), 0.0)

    def most_expensive_dish(self) -> Dish | None:
        if not self.items:
            return None
        return max((item.dish for item in self.items), key=lambda dish: dish.price)

    def set_status(self, new_status: str) -> None:
        if new_status not in ALLOWED_ORDER_STATUSES:
            raise ValueError(f"Invalid order status: {new_status}")
        self.status = new_status


def calculate_average_order_value(orders: list[Order]) -> float:
    if not orders:
        return 0.0
    return sum((order.total for order in orders), 0.0) / len(orders)