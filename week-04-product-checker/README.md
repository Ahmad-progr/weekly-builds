# Week 4: Product file checker in Python

A shop or review site often keeps its products in one JSON file. One missing price or a mistyped image link in that file can end up on a live page. This small command-line tool reads the file and lists the mistakes first.

It looks for four things:

1. **Missing fields:** every product needs an `id`, `name`, `price` and `image`, and none of them can be empty.
2. **Duplicate IDs:** two products can't share the same `id`.
3. **Badly formatted prices:** a price has to be text like `$24.99` or `$1,299.00`.
4. **Image URLs that can't be right:** a URL needs `http` or `https`, a full domain, a path to a file, and no spaces.

It never changes your file.

## How to run it

You need Python 3. There is nothing to install for the tool itself.

```bash
cd week-04-product-checker
python check_products.py sample_products.json
```

`sample_products.json` has eight made-up products with mistakes put in on purpose. Output:

```
steel-bottle-02: price: '18.5 USD' should look like $24.99
desk-lamp-01: id: product #3 repeats the ID of product #1
travel-mug-03: price: missing
office-chair-04: image: 'htps://images.example.com/office-chair-04.jpg' is not a valid image URL
product #6 (no id): id: missing
product #6 (no id): price: 32.99 should look like $24.99
product #6 (no id): image: '/images/laptop-stand.jpg' is not a valid image URL
notebook-06: name: empty
notebook-06: image: 'https://images.example.com/notebook 06.jpg' is not a valid image URL

Products checked: 8
Problems found: 9
```

Each line gives the product ID, the field and what is wrong. A product with no ID is named by its place in the file.

## Your own file

The file can be a plain list of products, like the sample, or an object with a `products` list inside it:

```json
{
  "products": [
    {
      "id": "desk-lamp-01",
      "name": "Foldable Desk Lamp",
      "price": "$24.99",
      "image": "https://images.example.com/desk-lamp-01.jpg"
    }
  ]
}
```

Extra fields are fine and are ignored. If your products need different fields, edit `REQUIRED_FIELDS` at the top of `check_products.py`.

## Exit codes

| Code | Meaning |
| --- | --- |
| 0 | No problems found |
| 1 | At least one problem found |
| 2 | The file could not be read or has no products |

Because a bad file gives a code other than 0, a script can run the checker and stop before anything is published.

## Tests

```bash
pip install -r requirements.txt
pytest
```

## How it works

- `check_product` checks one product and returns its problems as a list. `check_products` goes through the whole file and also remembers which IDs it has already seen.
- The price format is one regular expression, so `$9.9`, `9.99` and `$12,99.00` are all caught.
- `is_valid_image_url` splits the address into parts with `urlsplit` and checks each part.

## Good to know

- It checks the shape of an image URL and doesn't open it. A link that looks right can still be dead.
- Prices are in dollars only, and a number like `32.99` without quotes is reported too, so that every price in the file is written the same way.
