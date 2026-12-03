import pytest
from app.classify import classify_score

@pytest.mark.parametrize('score,expected',[(89.9,'B'),(74.9,'C'),(59.9,'D')])
def test_fractional_boundaries(score,expected):
    assert classify_score(score)==expected
