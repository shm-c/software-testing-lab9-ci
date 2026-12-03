"""SPEC R6: a successful order exposes total as float, including integer prices."""
from app.order.service import OrderService
from test_order_stub import StubInventory, StubNotify


def test_total_is_float_for_integer_price():
    order = OrderService(StubInventory(), StubNotify()).place_order('u', 's', 2, 10)
    assert order['status'] == 'created'
    assert order['notified'] is True
    assert order['total'] == 20.0
    assert type(order['total']) is float, 'SPEC R6 requires total: float'
