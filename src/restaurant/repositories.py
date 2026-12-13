from typing import Protocol
from restaurant.models import Order


class OrderRepository(Protocol):
    def save(self, order: Order) -> None:
        ...

    def get_by_id(self, order_id: int) -> Order | None:
        ...

    def list_all(self) -> list[Order]:
        ...

    def delete(self, order_id: int) -> bool:
        ...


class InMemoryOrderRepository:
    def __init__(self) -> None:
        self._orders: dict[int, Order] = {}

    def save(self, order: Order) -> None:
        self._orders[order.order_id] = order

    def get_by_id(self, order_id: int) -> Order | None:
        return self._orders.get(order_id)

    def list_all(self) -> list[Order]:
        return list(self._orders.values())

    def delete(self, order_id: int) -> bool:
        return self._orders.pop(order_id, None) is not None