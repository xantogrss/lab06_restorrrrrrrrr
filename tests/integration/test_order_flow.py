from pathlib import Path
from unittest.mock import AsyncMock, Mock
import pytest
from restaurant.exporters import import_menu_from_csv
from restaurant.models import Order
from restaurant.services import (
    DeliveryDispatchService,
    KitchenNotifier,
    OrderProcessingService,
    PaymentService,
)


@pytest.mark.integration
@pytest.mark.asyncio
async def test_full_restaurant_order_flow(tmp_path: Path, fake_repository) -> None:
    menu_csv = tmp_path / "daily_menu.csv"
    menu_csv.write_text(
        "dish_id,name,price,category\n"
        "1,Pho Bo,240.0,main\n"
        "2,Matcha Latte,90.0,drink\n",
        encoding="utf-8",
    )
    dishes = import_menu_from_csv(menu_csv)

    order = Order(order_id=303)
    order.add_dish(dishes[0], quantity=1)
    order.add_dish(dishes[1], quantity=2)

    payment = Mock(spec=PaymentService)
    payment.charge.return_value = "TX-303"
    notifier = Mock(spec=KitchenNotifier)

    order_service = OrderProcessingService(fake_repository, payment, notifier)
    tx_id = order_service.process_order(order)

    delivery_client = AsyncMock()
    delivery_client.schedule_delivery.return_value = {"tracking_id": "DEL-303"}
    delivery_service = DeliveryDispatchService(delivery_client)
    tracking_id = await delivery_service.dispatch(order, "Lviv, Horodotska 1")

    assert tx_id == "TX-303"
    assert order.status == "paid"
    assert tracking_id == "DEL-303"
    assert fake_repository.get_by_id(303) is not None
    notifier.notify_new_order.assert_called_once()
    delivery_client.schedule_delivery.assert_awaited_once()