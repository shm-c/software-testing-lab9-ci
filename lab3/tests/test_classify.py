import pytest
from app.classify import classify_score

@pytest.mark.parametrize('score,retake,appeal,expected', [
    (95,True,True,'A'), (95,False,True,'A'), (50,False,False,'D')])
def test_statement(score,retake,appeal,expected):
    assert classify_score(score,retake,appeal) == expected

@pytest.mark.parametrize('score', [-1,101])
def test_invalid(score):
    with pytest.raises(ValueError): classify_score(score)

@pytest.mark.parametrize('score,retake,appeal,expected', [
    (95,True,False,'B'), (80,True,False,'B'), (65,False,True,'B'),
    (0,False,False,'D'), (100,False,False,'A'), (90,False,False,'A'),
    (89,False,False,'B'), (75,False,False,'B'), (74,False,False,'C'),
    (60,False,False,'C'), (59,False,False,'D')])
def test_branch(score,retake,appeal,expected):
    assert classify_score(score,retake,appeal) == expected
