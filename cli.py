import json

import requests

BASE_URL = "http://127.0.0.1:5000"


def list_inventory():
    response = requests.get(f"{BASE_URL}/inventory")
    response.raise_for_status()
    items = response.json()
    for item in items:
        print(f"{item['id']}: {item['name']} | {item['category']} | price=${item['price']} | stock={item['stock']}")


def get_item(item_id):
    response = requests.get(f"{BASE_URL}/inventory/{item_id}")
    response.raise_for_status()
    item = response.json()
    print(json.dumps(item, indent=2))


def add_item():
    payload = {
        "name": input("Name: ").strip(),
        "category": input("Category: ").strip(),
        "price": float(input("Price: ").strip()),
        "stock": int(input("Stock: ").strip()),
        "barcode": input("Barcode (optional): ").strip() or None,
    }
    response = requests.post(f"{BASE_URL}/inventory", json=payload)
    response.raise_for_status()
    print(response.json())


def update_item(item_id):
    data = {}
    field = input("Field to update (price/stock/name/category): ").strip()
    value = input("New value: ").strip()
    if field in {"price"}:
        data[field] = float(value)
    elif field in {"stock"}:
        data[field] = int(value)
    else:
        data[field] = value

    response = requests.patch(f"{BASE_URL}/inventory/{item_id}", json=data)
    response.raise_for_status()
    print(response.json())


def delete_item(item_id):
    response = requests.delete(f"{BASE_URL}/inventory/{item_id}")
    response.raise_for_status()
    print(response.json())


def search_by_product_name():
    query = input("Product name: ").strip()
    response = requests.get(f"{BASE_URL}/api/products", params={"query": query})
    response.raise_for_status()
    print(response.json())


def import_product():
    payload = {
        "query": input("Product name: ").strip(),
        "category": input("Category (optional): ").strip() or "Imported",
        "price": float(input("Price: ").strip()),
        "stock": int(input("Stock: ").strip()),
    }
    response = requests.post(f"{BASE_URL}/api/products/import", json=payload)
    response.raise_for_status()
    print(response.json())


def main():
    while True:
        print("\nInventory CLI")
        print("1. List inventory")
        print("2. Get item")
        print("3. Add item")
        print("4. Update item")
        print("5. Delete item")
        print("6. Search product")
        print("7. Import product from Open Food Facts")
        print("8. Exit")
        choice = input("Select an option: ").strip()

        try:
            if choice == "1":
                list_inventory()
            elif choice == "2":
                get_item(int(input("Item ID: ").strip()))
            elif choice == "3":
                add_item()
            elif choice == "4":
                update_item(int(input("Item ID: ").strip()))
            elif choice == "5":
                delete_item(int(input("Item ID: ").strip()))
            elif choice == "6":
                search_by_product_name()
            elif choice == "7":
                import_product()
            elif choice == "8":
                break
            else:
                print("Invalid option")
        except Exception as exc:
            print(f"Error: {exc}")


if __name__ == "__main__":
    main()
