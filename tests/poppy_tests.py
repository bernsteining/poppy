import pytest

from poppy.main import Poppy


def test_greater_than():
    dummy_code = "8 > 6"
    poppy = Poppy()
    assert poppy.run(dummy_code)


def test_regex():
    dummy_code = '"Hello world" =~ "world"'
    poppy = Poppy()
    assert poppy.run(dummy_code)


def test_grouping():
    dummy_code = "(4*4)-(8*2)==0"
    poppy = Poppy()
    assert poppy.run(dummy_code)
