from flask import Blueprint, jsonify

products_bp = Blueprint("products", __name__)

# Data hardcoded (warm-up, belum pakai database). Isinya sama dengan seed Checkpoint 1.
PRODUCTS = [
    {"id": 1, "name": "Earphone Bluetooth", "price": 250000, "category": "Elektronik", "stock": 50},
    {"id": 2, "name": "Power Bank 10000mAh", "price": 180000, "category": "Elektronik", "stock": 40},
    {"id": 3, "name": "Keyboard Mekanik", "price": 750000, "category": "Elektronik", "stock": 15},
    {"id": 4, "name": "Kaos Polos Katun", "price": 65000, "category": "Fashion", "stock": 100},
    {"id": 5, "name": "Jaket Hoodie", "price": 275000, "category": "Fashion", "stock": 30},
    {"id": 6, "name": "Buku Belajar SQL", "price": 95000, "category": "Buku", "stock": 25},
    {"id": 7, "name": "Novel Fiksi Petualangan", "price": 85000, "category": "Buku", "stock": 35},
    {"id": 8, "name": "Blender Mini", "price": 320000, "category": "Peralatan Rumah", "stock": 20},
    {"id": 9, "name": "Set Panci Stainless", "price": 450000, "category": "Peralatan Rumah", "stock": 12},
    {"id": 10, "name": "Mouse Wireless", "price": 120000, "category": "Elektronik", "stock": 60},
]


@products_bp.get("/products")
def list_products():
    return jsonify(PRODUCTS)


@products_bp.get("/products/<int:product_id>")
def get_product(product_id):
    for product in PRODUCTS:
        if product["id"] == product_id:
            return jsonify(product)
    return jsonify(error="Produk tidak ditemukan"), 404
