import pytest
from restaurant.models import Dish, Order, OrderItem, calculate_average_order_value


def test_create_dish_and_order_item(soup_dish: Dish) -> None:
    item = OrderItem(dish=soup_dish, quantity=3)
    assert soup_dish.name == "Borscht"
    assert item.quantity == 3
    assert item.subtotal == pytest.approx(360.0)


@pytest.mark.parametrize(
    ("price", "quantity"),
    [
        pytest.param(0.01, 1, id="min_price_min_qty"),
        pytest.param(150.5, 2, id="normal_values"),
        pytest.param(999.99, 10, id="larger_values"),
    ],
)
def test_valid_boundary_price_and_quantity(dish_factory, price: float, quantity: int) -> None:
    dish = dish_factory(price=price)
    order = Order(order_id=1)
    order.add_dish(dish, quantity=quantity)
    assert order.total == pytest.approx(price * quantity)


@pytest.mark.parametrize("bad_price", [0.0, -0.01, -100.0])
def test_invalid_dish_price_raises_value_error(bad_price: float) -> None:
    with pytest.raises(ValueError, match="positive"):
        Dish(dish_id=1, name="Pasta", price=bad_price)


@pytest.mark.parametrize("bad_quantity", [0, -1, -5])
def test_invalid_order_item_quantity_raises_value_error(soup_dish: Dish, bad_quantity: int) -> None:
    with pytest.raises(ValueError, match="positive"):
        OrderItem(dish=soup_dish, quantity=bad_quantity)


def test_create_empty_order_add_and_remove_dishes(soup_dish: Dish, steak_dish: Dish) -> None:
    order = Order(order_id=50)
    assert order.is_empty
    assert order.total == pytest.approx(0.0)
    assert order.most_expensive_dish() is None

    order.add_item(OrderItem(dish=soup_dish, quantity=1))
    order.add_dish(soup_dish, quantity=2)
    order.add_dish(steak_dish, quantity=1)

    assert not order.is_empty
    assert len(order.items) == 2
    assert order.items[0].quantity == 3
    assert order.total == pytest.approx(120.0 * 3 + 450.0)
    assert order.most_expensive_dish() == steak_dish

    assert order.remove_dish(soup_dish.dish_id) is True
    assert order.remove_dish(soup_dish.dish_id) is False
    assert order.total == pytest.approx(450.0)


def test_average_order_value_empty_and_populated(sample_order: Order, dish_factory) -> None:
    assert calculate_average_order_value([]) == pytest.approx(0.0)

    second_order = Order(order_id=102)
    second_order.add_dish(dish_factory(price=210.0), quantity=1)

    avg = calculate_average_order_value([sample_order, second_order])
    expected_avg = (690.0 + 210.0) / 2
    assert avg == pytest.approx(expected_avg)