from __future__ import annotations

from typing import Any

import requests
from flask import Flask, jsonify, request


INVENTORY = [
    {
        "id": 1,
        "name": "Organic Almond Milk",
        "category": "Dairy Alternatives",
        "price": 3.99,
        "stock": 20,
        "barcode": "123456789012",
        "product_name": "Organic Almond Milk",
        "brands": "Silk",
        "ingredients_text": "Filtered water, almonds, cane sugar",
        "nutriscore_grade": "a",
    },
    {
        "id": 2,
        "name": "Whole Grain Bread",
        "category": "Bakery",
        "price": 4.49,
        "stock": 15,
        "barcode": "987654321098",
        "product_name": "Whole Grain Bread",
        "brands": "Grocery Co.",
        "ingredients_text": "Whole wheat flour, water, yeast",
        "nutriscore_grade": "b",
    },
]


def create_app() -> Flask:
    app = Flask(__name__)

    @app.route("/", methods=["GET"])
    def index():
        return jsonify({"message": "Inventory API is running", "inventory": "/inventory"})

    def find_item(item_id: int):
        for item in INVENTORY:
            if item["id"] == item_id:
                return item
        return None

    @app.route("/inventory", methods=["GET"])
    def get_inventory():
        return jsonify(INVENTORY)

    @app.route("/inventory/<int:item_id>", methods=["GET"])
    def get_inventory_item(item_id: int):
        item = find_item(item_id)
        if item is None:
            return jsonify({"error": "Item not found"}), 404
        return jsonify(item)

    @app.route("/inventory", methods=["POST"])
    def create_inventory_item():
        data = request.get_json(silent=True) or {}
        if not data:
            return jsonify({"error": "Request body is required"}), 400

        required_fields = ["name", "category", "price", "stock"]
        missing = [field for field in required_fields if field not in data]
        if missing:
            return jsonify({"error": f"Missing required fields: {', '.join(missing)}"}), 400

        new_item = {
            "id": max((item["id"] for item in INVENTORY), default=0) + 1,
            "name": data["name"],
            "category": data["category"],
            "price": float(data["price"]),
            "stock": int(data["stock"]),
            "barcode": data.get("barcode"),
        }

        inventory_item = {**new_item}
        INVENTORY.append(inventory_item)
        return jsonify(inventory_item), 201

    @app.route("/inventory/<int:item_id>", methods=["PATCH"])
    def update_inventory_item(item_id: int):
        item = find_item(item_id)
        if item is None:
            return jsonify({"error": "Item not found"}), 404

        data = request.get_json(silent=True) or {}
        for key, value in data.items():
            if key == "price":
                item[key] = float(value)
            elif key == "stock":
                item[key] = int(value)
            else:
                item[key] = value

        return jsonify(item)

    @app.route("/inventory/<int:item_id>", methods=["DELETE"])
    def delete_inventory_item(item_id: int):
        item = find_item(item_id)
        if item is None:
            return jsonify({"error": "Item not found"}), 404

        INVENTORY.remove(item)
        return jsonify({"message": "Item deleted successfully"})

    @app.route("/api/products", methods=["GET"])
    def fetch_product_details():
        query = request.args.get("query")
        barcode = request.args.get("barcode")

        if not query and not barcode:
            return jsonify({"error": "Provide a product query or barcode"}), 400

        if barcode:
            url = f"https://world.openfoodfacts.org/api/v2/search?code={barcode}&fields=code,product_name,brands,ingredients_text,nutriscore_grade"
        else:
            url = f"https://world.openfoodfacts.org/cgi/search.pl?search_terms={query}&search_simple=1&action=process&json=1"

        response = requests.get(url, timeout=10)
        if response.status_code != 200:
            return jsonify({"error": "Failed to fetch product details"}), 502

        payload = response.json()
        product_data = None

        if isinstance(payload, dict):
            if payload.get("products"):
                product_data = payload["products"][0]
            elif payload.get("product"):
                product_data = payload["product"]

        if not product_data:
            return jsonify({"error": "Product not found"}), 404

        return jsonify(
            {
                "product_name": product_data.get("product_name", product_data.get("name", "")),
                "brands": product_data.get("brands", ""),
                "ingredients_text": product_data.get("ingredients_text", ""),
                "nutriscore_grade": product_data.get("nutriscore_grade", ""),
                "status": payload.get("status", 1),
            }
        )

    @app.route("/api/products/import", methods=["POST"])
    def import_product():
        data = request.get_json(silent=True) or {}
        query = data.get("query")
        barcode = data.get("barcode")

        if not query and not barcode:
            return jsonify({"error": "Provide a product query or barcode"}), 400

        if barcode:
            url = f"https://world.openfoodfacts.org/api/v2/search?code={barcode}&fields=code,product_name,brands,ingredients_text,nutriscore_grade"
        else:
            url = f"https://world.openfoodfacts.org/cgi/search.pl?search_terms={query}&search_simple=1&action=process&json=1"

        response = requests.get(url, timeout=10)
        if response.status_code != 200:
            return jsonify({"error": "Failed to fetch product details"}), 502

        payload = response.json()
        if payload.get("products"):
            product_data = payload["products"][0]
        else:
            product_data = payload.get("product")

        if not product_data:
            return jsonify({"error": "Product not found"}), 404

        imported_item = {
            "id": max((item["id"] for item in INVENTORY), default=0) + 1,
            "name": product_data.get("product_name", product_data.get("name", "Imported product")),
            "category": data.get("category", "Imported"),
            "price": float(data.get("price", 0)),
            "stock": int(data.get("stock", 0)),
            "barcode": product_data.get("code", barcode),
            "product_name": product_data.get("product_name", product_data.get("name", "")),
            "brands": product_data.get("brands", ""),
            "ingredients_text": product_data.get("ingredients_text", ""),
            "nutriscore_grade": product_data.get("nutriscore_grade", ""),
        }
        INVENTORY.append(imported_item)
        return jsonify(imported_item), 201

    return app


app = create_app()
