class RestaurantError(Exception):
    """Базовий виняток системи обліку замовлень ресторану."""


class ValidationError(RestaurantError):
    """Помилка валідації даних моделі або вхідного параметра."""

    def __init__(self, message: str, field: str | None = None) -> None:
        super().__init__(message)
        self.field = field


class MalformedRecordError(RestaurantError):
    """Виникає при некоректному форматі запису під час імпорту."""

    def __init__(self, message: str, field: str | None = None, line: int | None = None) -> None:
        super().__init__(message)
        self.field = field
        self.line = line


class InvalidCategoryError(RestaurantError):
    """Виникає, якщо категорія страви не дозволена конфігурацією."""


class EmptyOrderError(RestaurantError):
    """Виникає при спробі виконати дію над порожнім замовленням."""


class PaymentProcessingError(RestaurantError):
    """Виникає при помилці оплати замовлення."""