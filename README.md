# Система обліку замовлень ресторану (Варіант 11)

## Встановлення залежностей
```bash
python -m pip install -e ".[dev]"
Запуск тестів та coverage
pytest -v --cov=restaurant --cov-branch --cov-report=term-missing --cov-report=html
## 3. Код застосунку (`src/restaurant/`)

### `src/restaurant/__init__.py`
```python
from restaurant.exceptions import (
    InvalidCategoryError,
    MalformedRecordError,
    PaymentProcessingError,
    RestaurantError,
)
from restaurant.models import Dish, Order, OrderItem

__all__ = [
    "Dish",
    "Order",
    "OrderItem",
    "RestaurantError",
    "MalformedRecordError",
    "InvalidCategoryError",
    "PaymentProcessingError",
]