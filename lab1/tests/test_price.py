import pytest
from app.price import apply_discount, calc_tax, final_price

class TestApplyDiscount:
    def test_regular(self):
        assert apply_discount(100, .1) == pytest.approx(90)
    def test_boundary_rate_zero(self):
        assert apply_discount(100, 0) == pytest.approx(100)
    def test_boundary_rate_max(self):
        assert apply_discount(100, .30) == pytest.approx(70)
    def test_invalid_rate_over_max(self):
        with pytest.raises(ValueError): apply_discount(100, .31)
    def test_invalid_amount_negative(self):
        with pytest.raises(ValueError): apply_discount(-.01, .1)
    def test_rounding_half_up(self):
        assert apply_discount(.125, 0) == pytest.approx(.13)
    def test_zero(self):
        assert apply_discount(0, .3) == pytest.approx(0)
    def test_negative_rate(self):
        with pytest.raises(ValueError): apply_discount(100, -.01)

class TestCalcTax:
    def test_general(self):
        assert calc_tax(100, 'general') == pytest.approx(13)
    def test_agri(self):
        assert calc_tax(100, 'agri') == pytest.approx(9)
    def test_service(self):
        assert calc_tax(100, 'service') == pytest.approx(6)
    def test_unknown_category(self):
        with pytest.raises(ValueError, match='unknown category'): calc_tax(100, 'General')
    def test_negative_amount(self):
        with pytest.raises(ValueError): calc_tax(-.01, 'general')

class TestFinalPrice:
    def test_member_minus_five(self):
        assert final_price(100, .1, 'general', True) == pytest.approx(96.70)
    def test_member_not_below_zero(self):
        assert final_price(1, 0, 'service', True) == pytest.approx(0)
    def test_tax_is_on_discounted_price(self):
        assert final_price(100, .1, 'general') == pytest.approx(101.70)
