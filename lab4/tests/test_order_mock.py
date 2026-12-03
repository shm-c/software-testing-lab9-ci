from unittest.mock import Mock, create_autospec
import pytest
from app.order.clients import InventoryClient, NotifyClient
from app.order.service import OrderService, OrderError
def dependencies():
    inv=create_autospec(InventoryClient,instance=True)
    note=create_autospec(NotifyClient,instance=True)
    inv.reserve.return_value=True
    note.send.return_value=True
    return inv,note
def test_success_interaction():
    inv,note=dependencies()
    result=OrderService(inv,note).place_order('u9','SKU-2',3,5.5)
    assert result['total'] == 16.5
    inv.reserve.assert_called_once_with('SKU-2',3)
    note.send.assert_called_once()
    args, _ = note.send.call_args
    assert args[0] == 'u9'
    assert '16.50' in args[1]
@pytest.mark.parametrize('qty',[0,-1])
def test_bad_qty_no_calls(qty):
    inv,note=dependencies()
    with pytest.raises(OrderError): OrderService(inv,note).place_order('u','s',qty,10)
    inv.reserve.assert_not_called()
    note.send.assert_not_called()
def test_stock_no_notification():
    inv,note=dependencies(); inv.reserve.return_value=False
    with pytest.raises(OrderError): OrderService(inv,note).place_order('u','s',1,10)
    inv.reserve.assert_called_once_with('s',1)
    note.send.assert_not_called()
def test_timeout_no_retry():
    inv,note=dependencies(); note.send.side_effect=ConnectionError('timeout')
    assert OrderService(inv,note).place_order('u','s',1,10)['notified'] is False
    note.send.assert_called_once()
    args, _ = note.send.call_args
    assert args[0] == 'u'
    assert '10.00' in args[1]
    inv.reserve.assert_called_once_with('s',1)
