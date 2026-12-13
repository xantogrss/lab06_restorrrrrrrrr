from collections.abc import Iterator
import pytest
from restaurant.models import Dish, Order
from restaurant.repositories import InMemoryOrderRepository


@pytest.fixture
def soup_dish() -> Dish:
    return Dish(dish_id=1, name="Borscht", price=120.0, category="main")


@pytest.fixture
def steak_dish() -> Dish:
    return Dish(dish_id=2, name="Ribeye Steak", price=450.0, category="main")


@pytest.fixture
def dish_factory():
    counter = {"id": 10}

    def _create_dish(
        *,
        dish_id: int | None = None,
        name: str = "Pizza Margherita",
        price: float = 210.0,
        category: str = "main",
    ) -> Dish:
        if dish_id is None:
            counter["id"] += 1
            dish_id = counter["id"]
        return Dish(dish_id=dish_id, name=name, price=price, category=category)

    return _create_dish


@pytest.fixture
def sample_order(soup_dish: Dish, steak_dish: Dish) -> Order:
    order = Order(order_id=101)
    order.add_dish(soup_dish, quantity=2)
    order.add_dish(steak_dish, quantity=1)
    return order


@pytest.fixture
def fake_repository() -> Iterator[InMemoryOrderRepository]:
    repo = InMemoryOrderRepository()
    yield repo
    for order in list(repo.list_all()):
        repo.delete(order.order_id)