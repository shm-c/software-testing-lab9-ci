# 审计后采纳的独立 AI 候选，依据 SPEC §1/§2。
import pytest
from app.price import apply_discount, calc_tax
# SPEC §2：零金额的农业品类税额为0。
def test_ai_zero_tax():
    assert calc_tax(0, 'agri') == pytest.approx(0)
# SPEC §1：折扣力度.29位于合法上限.30以内，100元折后为71元。
def test_ai_upper_neighbour():
    assert apply_discount(100, .29) == pytest.approx(71)
