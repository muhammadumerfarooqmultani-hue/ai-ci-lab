import pytest

from app.inventory import add_stock, low_stock, remove_stock

STOCK = {"pen": 10, "book": 2, "bag": 0}


@pytest.mark.core
def test_add_stock_existing_item():
    assert add_stock(STOCK, "pen", 5)["pen"] == 15


@pytest.mark.core
def test_remove_stock_reduces_quantity():
    assert remove_stock(STOCK, "pen", 4)["pen"] == 6


@pytest.mark.core
def test_remove_more_than_held_raises():
    with pytest.raises(ValueError):
        remove_stock(STOCK, "book", 3)


def test_add_stock_new_item():
    assert add_stock(STOCK, "ink", 7)["ink"] == 7


def test_remove_missing_item_raises():
    with pytest.raises(ValueError):
        remove_stock(STOCK, "ink", 1)


def test_remove_all_stock_leaves_zero():
    assert remove_stock(STOCK, "book", 2)["book"] == 0


def test_low_stock_returns_items_at_or_below_threshold():
    assert low_stock(STOCK, 2) == ["bag", "book"]


def test_invalid_quantity_raises():
    with pytest.raises(ValueError):
        add_stock(STOCK, "pen", 0)


def test_original_stock_not_modified():
    add_stock(STOCK, "pen", 1)
    remove_stock(STOCK, "pen", 1)
    assert STOCK == {"pen": 10, "book": 2, "bag": 0}
