import pytest
from app.order.service import OrderService, OrderError
class StubInventory:
    def __init__(self, ok=True): self.ok=ok
    def reserve(self, sku, qty): return self.ok
class StubNotify:
    def __init__(self, fail=False): self.fail=fail
    def send(self, user, text):
        if self.fail: raise ConnectionError('controlled timeout')
        return True
def test_success():
    assert OrderService(StubInventory(),StubNotify()).place_order('u','s',2,10) == {'status':'created','notified':True,'total':20}
def test_stock_failure():
    with pytest.raises(OrderError,match='out of stock'):
        OrderService(StubInventory(False),StubNotify()).place_order('u','s',1,10)
@pytest.mark.parametrize('qty',[0,-1])
def test_bad_qty(qty):
    with pytest.raises(OrderError,match='qty must be positive'):
        OrderService(StubInventory(),StubNotify()).place_order('u','s',qty,10)
def test_timeout():
    assert OrderService(StubInventory(),StubNotify(True)).place_order('u','s',1,10) == {'status':'created','notified':False,'total':10}
def test_fractional_price():
    assert OrderService(StubInventory(),StubNotify()).place_order('u','s',3,5.5)['total'] == pytest.approx(16.5)
