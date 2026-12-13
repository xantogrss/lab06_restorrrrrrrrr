import json
from pathlib import Path
from unittest.mock import Mock
import pytest
from restaurant.exporters import export_order_to_json
from restaurant.models import Order
from restaurant.services import KitchenNotifier, OrderProcessingService, PaymentService


@pytest.mark.integration
def test_process_and_export_order_pipeline(
    tmp_path: Path,
    sample_order: Order,
    fake_repository,
) -> None:
    payment = Mock(spec=PaymentService)
    payment.charge.return_value = "TX-500"
    notifier = Mock(spec=KitchenNotifier)

    service = OrderProcessingService(fake_repository, payment, notifier)
    service.process_order(sample_order)

    saved_order = fake_repository.get_by_id(sample_order.order_id)
    assert saved_order is not None

    export_file = tmp_path / "exported_order.json"
    export_order_to_json(saved_order, export_file)

    exported = json.loads(export_file.read_text(encoding="utf-8"))
    assert exported["status"] == "paid"
    assert exported["total"] == pytest.approx(sample_order.total)