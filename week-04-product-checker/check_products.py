"""Product file checker for the command line.

Reads a products.json-style file and reports missing fields, duplicate
product IDs, badly formatted prices and image URLs that can't be right.
It never changes the file and never goes online.
"""

import argparse
import json
import re
import sys
from urllib.parse import urlsplit

REQUIRED_FIELDS = ("id", "name", "price", "image")

# $24.99, $1299.00 or $1,299.00
PRICE_PATTERN = re.compile(r"\$([0-9]+|[0-9]{1,3}(,[0-9]{3})+)\.[0-9]{2}")


def load_products(path):
    """Return the list of products in a JSON file.

    The file can be a plain list, or an object with a "products" list in it.
    """
    with open(path, encoding="utf-8-sig") as file:
        data = json.load(file)
    if isinstance(data, dict):
        data = data.get("products")
    if not isinstance(data, list):
        raise ValueError('expected a list of products, or an object with a "products" list')
    if not data:
        raise ValueError("there are no products in the file")
    return data


def is_empty(value):
    """True for a value that is null or blank text."""
    return value is None or (isinstance(value, str) and not value.strip())


def is_valid_price(price):
    """True for prices written like $24.99 or $1,299.00."""
    return isinstance(price, str) and PRICE_PATTERN.fullmatch(price) is not None


def is_valid_image_url(url):
    """True if the text has the shape of a web address. The link is not opened."""
    if not isinstance(url, str) or re.search(r"\s", url):
        return False
    try:
        parts = urlsplit(url)
        host = parts.hostname or ""
    except ValueError:
        return False
    has_file = parts.path not in ("", "/")
    return parts.scheme in ("http", "https") and "." in host.strip(".") and has_file


def label(product, position):
    """Name a product by its ID, or by its place in the file if it has none."""
    if isinstance(product, dict) and not is_empty(product.get("id")):
        return str(product["id"]).strip()
    return f"product #{position} (no id)"


def check_product(product):
    """Return a list of (field, message) problems for one product."""
    if not isinstance(product, dict):
        return [("product", "should be an object with fields")]

    problems = []
    for field in REQUIRED_FIELDS:
        if field not in product:
            problems.append((field, "missing"))
        elif is_empty(product[field]):
            problems.append((field, "empty"))

    price = product.get("price")
    if not is_empty(price) and not is_valid_price(price):
        problems.append(("price", f"{price!r} should look like $24.99"))

    image = product.get("image")
    if not is_empty(image) and not is_valid_image_url(image):
        problems.append(("image", f"{image!r} is not a valid image URL"))
    return problems


def check_products(products):
    """Return a list of (product label, field, message) for the whole file."""
    problems = []
    first_seen = {}
    for position, product in enumerate(products, start=1):
        name = label(product, position)
        if isinstance(product, dict) and not is_empty(product.get("id")):
            if name in first_seen:
                message = f"product #{position} repeats the ID of product #{first_seen[name]}"
                problems.append((name, "id", message))
            else:
                first_seen[name] = position
        for field, message in check_product(product):
            problems.append((name, field, message))
    return problems


def main(argv=None):
    """Check one file. Returns 0 if it is clean, 1 if it has problems, 2 if it can't be read."""
    parser = argparse.ArgumentParser(description="Find mistakes in a products.json file.")
    parser.add_argument("file", help="JSON file with a list of products")
    args = parser.parse_args(argv)

    try:
        products = load_products(args.file)
    except (OSError, ValueError) as error:
        print(f"Error: could not check {args.file}: {error}", file=sys.stderr)
        return 2

    problems = check_products(products)
    for name, field, message in problems:
        print(f"{name}: {field}: {message}")
    if problems:
        print()
    print(f"Products checked: {len(products)}")
    print(f"Problems found: {len(problems)}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
