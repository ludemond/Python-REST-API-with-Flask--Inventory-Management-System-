# Inventory Management System

A Flask-based REST API and CLI for managing inventory items with integration to the OpenFoodFacts API.

## Features

- View all inventory items
- Fetch a single inventory item by ID
- Add new inventory products
- Update item price and stock
- Delete inventory items
- Search external product details by name or barcode
- CLI utility for interacting with the API

## Project Structure

- `inventory_app/app.py` — Flask API and route handlers
- `inventory_app/__init__.py` — app package entry point
- `tests/test_inventory_api.py` — unit tests for API behavior

## Setup

1. Create a virtual environment:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```
2. Install dependencies:
   ```bash
   python -m pip install --upgrade pip
   python -m pip install flask requests pytest
   ```
3. Run the app:
   ```bash
   flask --app inventory_app.app run --debug
   ```

## API Endpoints

### GET /inventory
Returns the full inventory list.

### GET /inventory/<id>
Returns a single inventory item.

### POST /inventory
Adds an inventory item.

Example JSON payload:
```json
{
  "name": "Bananas",
  "category": "Produce",
  "price": 1.25,
  "stock": 50,
  "barcode": "123456789012"
}
```

### PATCH /inventory/<id>
Updates an item's fields.

Example JSON payload:
```json
{
  "price": 2.99,
  "stock": 25
}
```

### DELETE /inventory/<id>
Deletes an item.

### GET /api/products?query=my+product
Fetches product details from OpenFoodFacts using a product name.

### GET /api/products?barcode=3017624010701
Fetches product details using a barcode.

## CLI Usage

The project can be used through a script or by making requests with tools like curl.

Example commands:
```bash
curl http://127.0.0.1:5000/inventory
curl -X POST http://127.0.0.1:5000/inventory -H "Content-Type: application/json" -d '{"name":"Bananas","category":"Produce","price":1.25,"stock":50}'
curl http://127.0.0.1:5000/api/products?query=Organic%20Almond%20Milk
```

## Testing

Run tests with:
```bash
source .venv/bin/activate
python -m pytest -q
```

## Notes

This project uses a temporary in-memory list to simulate the database, which matches the assignment requirements for a small inventory management system.
