# M2/M3 存活后增加的规格断言，不改变原测试集。
import pytest
from app.price import calc_tax, final_price

def test_small_tax_rate_change():
    assert calc_tax(1000, 'general') == pytest.approx(130)

def test_rounding_makes_order_observable():
    # .12折后.11，税.01，总额.12；先对原价计税.02再折税.02，总额.13。
    assert final_price(.12, .1, 'general') == pytest.approx(.12)
