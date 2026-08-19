# Python REST API with Flask: Inventory Management System

## Run the API

From the project directory, start Flask with the project virtual environment:

```bash
.venv/bin/python -m flask --app inventory_app.app run --host 127.0.0.1 --port 5000
```

Open `http://127.0.0.1:5000/` to confirm the API is running.

## Routes

- `GET /inventory` lists all inventory items.
- `GET /inventory/<id>` returns one item.
- `POST /inventory` creates an item with `name`, `category`, `price`, and `stock`.
- `PATCH /inventory/<id>` updates an item.
- `DELETE /inventory/<id>` removes an item.
- `GET /api/products?query=<name>` looks up product details using Open Food Facts.
- `POST /api/products/import` looks up a product and adds it to the inventory array. Include `query` or `barcode`; `price`, `stock`, and `category` are optional.

## CLI and tests

Run the command-line client in a second terminal:

```bash
.venv/bin/python cli.py
```

Run the test suite:

```bash
.venv/bin/python -m pytest -q
```
