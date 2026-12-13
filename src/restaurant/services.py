from typing import Protocol
from restaurant.exceptions import EmptyOrderError, PaymentProcessingError
from restaurant.models import Order
from restaurant.repositories import OrderRepository


class PaymentService(Protocol):
    def charge(self, order_id: int, amount: float) -> str:
        ...


class KitchenNotifier(Protocol):
    def notify_new_order(self, order_id: int, summary: str) -> None:
        ...


class AsyncDeliveryService(Protocol):
    async def schedule_delivery(self, order_id: int, address: str) -> dict[str, str]:
        ...


class OrderProcessingService:
    def __init__(
        self,
        repository: OrderRepository,
        payment_service: PaymentService,
        kitchen_notifier: KitchenNotifier,
    ) -> None:
        self._repository = repository
        self._payment_service = payment_service
        self._kitchen_notifier = kitchen_notifier

    def process_order(self, order: Order) -> str:
        if order.is_empty:
            raise EmptyOrderError("Cannot process an empty order")

        try:
            transaction_id = self._payment_service.charge(order.order_id, order.total)
        except Exception as exc:
            order.set_status("payment_failed")
            self._repository.save(order)
            raise PaymentProcessingError(f"Payment failed for order {order.order_id}") from exc

        order.set_status("paid")
        self._repository.save(order)
        self._kitchen_notifier.notify_new_order(
            order.order_id,
            f"Order #{order.order_id} paid ({transaction_id}), total={order.total:.2f}",
        )
        return transaction_id


class DeliveryDispatchService:
    def __init__(self, delivery_service: AsyncDeliveryService) -> None:
        self._delivery_service = delivery_service

    async def dispatch(self, order: Order, address: str) -> str:
        if order.is_empty:
            raise EmptyOrderError("Cannot dispatch an empty order")
        if not isinstance(address, str) or not address.strip():
            raise ValueError("Delivery address must not be empty")

        response = await self._delivery_service.schedule_delivery(order.order_id, address.strip())
        return response["tracking_id"]