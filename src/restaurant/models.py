from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class Dish:
    dish_id: int
    name: str
    price: float
    category: str = "main"

    def __post_init__(self) -> None:
        if not self.name or not self.name.strip():
            raise ValueError("Dish name must not be empty")
        if self.price <= 0:
            raise ValueError("Dish price must be positive")
        if not self.category or not self.category.strip():
            raise ValueError("Dish category must not be empty")


@dataclass(slots=True)
class OrderItem:
    dish: Dish
    quantity: int = 1

    def __post_init__(self) -> None:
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

    def add_dish(self, dish: Dish, quantity: int = 1) -> None:
        for item in self.items:
            if item.dish.dish_id == dish.dish_id:
                if quantity <= 0:
                    raise ValueError("Quantity must be positive")
                item.quantity += quantity
                return
        self.items.append(OrderItem(dish=dish, quantity=quantity))

    @property
    def is_empty(self) -> bool:
        return len(self.items) == 0

    @property
    def total(self) -> float:
        return sum(item.subtotal for item in self.items)

    def most_expensive_dish(self) -> Dish | None:
        if not self.items:
            return None
        return max((item.dish for item in self.items), key=lambda d: d.price)


def calculate_average_order_value(orders: list[Order]) -> float:
    if not orders:
        return 0.0
    return sum(order.total for order in orders) / len(orders)