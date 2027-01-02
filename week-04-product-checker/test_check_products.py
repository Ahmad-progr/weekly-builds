import json
from pathlib import Path

import pytest

from check_products import (
    check_product,
    check_products,
    is_valid_image_url,
    is_valid_price,
    load_products,
    main,
)

SAMPLE = Path(__file__).with_name("sample_products.json")


def product(**changes):
    """A correct product, with any fields you want to change."""
    fields = {
        "id": "mug-1",
        "name": "Mug",
        "price": "$9.99",
        "image": "https://images.example.com/mug.jpg",
    }
    fields.update(changes)
    return fields


def write(tmp_path, data):
    path = tmp_path / "products.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return str(path)


def test_correct_product_has_no_problems():
    assert check_product(product()) == []


@pytest.mark.parametrize("field", ["id", "name", "price", "image"])
def test_missing_field_is_reported(field):
    broken = product()
    del broken[field]
    assert check_product(broken) == [(field, "missing")]


@pytest.mark.parametrize("value", [None, "", "   "])
def test_empty_field_is_reported_once(value):
    assert check_product(product(price=value)) == [("price", "empty")]


def test_entry_that_is_not_an_object():
    assert check_products(["mug"]) == [
        ("product #1 (no id)", "product", "should be an object with fields")
    ]


def test_duplicate_id_names_both_positions():
    problems = check_products([product(), product(id="cup-2"), product(id=" mug-1 ")])
    assert problems == [("mug-1", "id", "product #3 repeats the ID of product #1")]


def test_two_products_without_ids_are_not_duplicates():
    problems = check_products([product(id=""), product(id="")])
    assert problems == [
        ("product #1 (no id)", "id", "empty"),
        ("product #2 (no id)", "id", "empty"),
    ]


@pytest.mark.parametrize("price", ["$9.99", "$0.50", "$1299.00", "$1,299.00", "$12,345,678.90"])
def test_good_prices(price):
    assert is_valid_price(price)


@pytest.mark.parametrize(
    "price", ["9.99", "$9.9", "$9", "$12,99.00", "$1,2999.00", "9.99 USD", "$ 9.99", "$-9.99", "$9.99\n", 9.99]
)
def test_bad_prices(price):
    assert not is_valid_price(price)


@pytest.mark.parametrize(
    "url",
    [
        "https://images.example.com/mug.jpg",
        "http://example.com/a/b.png",
        "https://images.example.com/mug?w=800",
    ],
)
def test_good_image_urls(url):
    assert is_valid_image_url(url)


@pytest.mark.parametrize(
    "url",
    [
        "htps://example.com/mug.jpg",
        "/images/mug.jpg",
        "example.com/mug.jpg",
        "https://example/mug.jpg",
        "https://example.com/",
        "https:///mug.jpg",
        "https://example.com/my mug.jpg",
        "https://[broken/mug.jpg",
        42,
    ],
)
def test_bad_image_urls(url):
    assert not is_valid_image_url(url)


def test_load_accepts_a_list_or_a_products_object(tmp_path):
    assert load_products(write(tmp_path, [product()])) == [product()]
    assert load_products(write(tmp_path, {"products": [product()]})) == [product()]


def test_clean_file_exits_with_0(tmp_path, capsys):
    assert main([write(tmp_path, [product()])]) == 0
    assert "Problems found: 0" in capsys.readouterr().out


def test_sample_file_exits_with_1_and_names_every_mistake(capsys):
    assert main([str(SAMPLE)]) == 1
    lines = capsys.readouterr().out.splitlines()
    assert [line.split(": ")[:2] for line in lines[:9]] == [
        ["steel-bottle-02", "price"],
        ["desk-lamp-01", "id"],
        ["travel-mug-03", "price"],
        ["office-chair-04", "image"],
        ["product #6 (no id)", "id"],
        ["product #6 (no id)", "price"],
        ["product #6 (no id)", "image"],
        ["notebook-06", "name"],
        ["notebook-06", "image"],
    ]
    assert lines[-2:] == ["Products checked: 8", "Problems found: 9"]


@pytest.mark.parametrize("text", ["not json", "{}", "[]", '"mug"'])
def test_unreadable_file_exits_with_2(tmp_path, capsys, text):
    path = tmp_path / "bad.json"
    path.write_text(text, encoding="utf-8")
    assert main([str(path)]) == 2
    assert "Error: could not check" in capsys.readouterr().err


def test_file_that_does_not_exist_exits_with_2(tmp_path):
    assert main([str(tmp_path / "nothing.json")]) == 2
