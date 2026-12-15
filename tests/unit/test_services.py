from unittest.mock import AsyncMock, MagicMock, Mock, create_autospec
import pytest
from restaurant.exceptions import EmptyOrderError, PaymentProcessingError
from restaurant.models import Order
from restaurant.services import (
    DeliveryDispatchService,
    KitchenNotifier,
    OrderProcessingService,
    PaymentService,
)


def test_process_order_success_and_interactions(
    sample_order: Order,
    fake_repository,
) -> None:
    payment = create_autospec(PaymentService, instance=True)
    payment.charge.return_value = "TX-777"
    notifier = MagicMock(spec=KitchenNotifier)

    service = OrderProcessingService(
        repository=fake_repository,
        payment_service=payment,
        kitchen_notifier=notifier,
    )
    tx_id = service.process_order(sample_order)

    assert tx_id == "TX-777"
    assert sample_order.status == "paid"
    assert fake_repository.get_by_id(sample_order.order_id) == sample_order
    payment.charge.assert_called_once_with(sample_order.order_id, sample_order.total)
    notifier.notify_new_order.assert_called_once()


def test_process_order_payment_failure_side_effect_does_not_notify(
    sample_order: Order,
    fake_repository,
) -> None:
    payment = Mock(spec=PaymentService)
    payment.charge.side_effect = RuntimeError("Card declined")
    notifier = Mock(spec=KitchenNotifier)

    service = OrderProcessingService(
        repository=fake_repository,
        payment_service=payment,
        kitchen_notifier=notifier,
    )

    with pytest.raises(PaymentProcessingError, match="Payment failed") as exc_info:
        service.process_order(sample_order)

    assert isinstance(exc_info.value.__cause__, RuntimeError)
    assert sample_order.status == "payment_failed"
    notifier.notify_new_order.assert_not_called()


def test_process_empty_order_raises_empty_order_error(fake_repository) -> None:
    payment = Mock(spec=PaymentService)
    notifier = Mock(spec=KitchenNotifier)
    service = OrderProcessingService(fake_repository, payment, notifier)

    with pytest.raises(EmptyOrderError, match="empty"):
        service.process_order(Order(order_id=999))

    payment.charge.assert_not_called()
    notifier.notify_new_order.assert_not_called()


@pytest.mark.asyncio
async def test_async_delivery_dispatch_success(sample_order: Order) -> None:
    delivery_client = AsyncMock()
    delivery_client.schedule_delivery.return_value = {"tracking_id": "TRK-900"}

    service = DeliveryDispatchService(delivery_client)
    tracking = await service.dispatch(sample_order, "Shevchenka St 10")

    assert tracking == "TRK-900"
    delivery_client.schedule_delivery.assert_awaited_once_with(
        sample_order.order_id,
        "Shevchenka St 10",
    )


@pytest.mark.asyncio
async def test_async_delivery_dispatch_empty_address_raises(sample_order: Order) -> None:
    delivery_client = AsyncMock()
    service = DeliveryDispatchService(delivery_client)

    with pytest.raises(ValueError, match="address"):
        await service.dispatch(sample_order, "   ")

    delivery_client.schedule_delivery.assert_not_awaited()