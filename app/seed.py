from datetime import datetime, timedelta

import click
from flask.cli import with_appcontext
from werkzeug.security import generate_password_hash

from .extensions import db
from .models import Category, Order, Payment, Product, User, order_items


@click.command("seed")
@with_appcontext
def seed_command():
    """Isi database dengan data sample yang sama seperti seed.sql Checkpoint 1."""
    if db.session.execute(db.select(User).limit(1)).first():
        click.echo("Tabel users sudah berisi data, seed dilewati.")
        return

    # --- users (password semua: password123) ---
    pw = generate_password_hash("password123")
    users = [
        User(username=n, email=f"{n}@revoshop.test", password_hash=pw)
        for n in ("budi", "siti", "andi", "dewi", "rina", "joko")
    ]
    db.session.add_all(users)

    # --- categories ---
    categories = [
        Category(name=n) for n in ("Elektronik", "Fashion", "Buku", "Peralatan Rumah")
    ]
    db.session.add_all(categories)
    db.session.flush()  # supaya id terisi

    budi, siti, andi, dewi, rina, joko = users
    elektronik, fashion, buku, rumah = categories

    # --- products ---
    rows = [
        (elektronik, budi, "Earphone Bluetooth", "Earphone nirkabel, baterai 20 jam", 250000, 50),
        (elektronik, budi, "Power Bank 10000mAh", "Fast charging, dua port USB", 180000, 40),
        (elektronik, siti, "Keyboard Mekanik", "Switch blue, layout TKL", 750000, 15),
        (fashion, siti, "Kaos Polos Katun", "Bahan katun combed 30s", 65000, 100),
        (fashion, budi, "Jaket Hoodie", "Fleece tebal, tersedia M-XL", 275000, 30),
        (buku, siti, "Buku Belajar SQL", "Panduan SQL untuk pemula", 95000, 25),
        (buku, budi, "Novel Fiksi Petualangan", "Cetakan terbaru, 320 halaman", 85000, 35),
        (rumah, siti, "Blender Mini", "Kapasitas 600 ml", 320000, 20),
        (rumah, budi, "Set Panci Stainless", "Isi 5 buah, tahan karat", 450000, 12),
        (elektronik, siti, "Mouse Wireless", "Sensor optik 1600 DPI", 120000, 60),
    ]
    products = [
        Product(
            category_id=c.id,
            seller_id=s.id,
            name=name,
            description=desc,
            price=price,
            stock=stock,
        )
        for c, s, name, desc, price, stock in rows
    ]
    db.session.add_all(products)

    # --- orders ---
    orders = [
        Order(user_id=andi.id, total=380000, status="paid"),
        Order(user_id=dewi.id, total=750000, status="shipped"),
        Order(user_id=rina.id, total=275000, status="completed"),
        Order(user_id=andi.id, total=630000, status="pending"),
        Order(user_id=joko.id, total=395000, status="paid"),
        Order(user_id=dewi.id, total=320000, status="cancelled"),
    ]
    db.session.add_all(orders)
    db.session.flush()

    # --- order_items: many-to-many (order 1, 3, 4, 5 punya lebih dari satu produk) ---
    p = products
    o1, o2, o3, o4, o5, o6 = orders
    items = [
        (o1, p[0], 1, 250000),
        (o1, p[3], 2, 65000),
        (o2, p[2], 1, 750000),
        (o3, p[5], 2, 95000),
        (o3, p[6], 1, 85000),
        (o4, p[8], 1, 450000),
        (o4, p[1], 1, 180000),
        (o5, p[9], 1, 120000),
        (o5, p[4], 1, 275000),
        (o6, p[7], 1, 320000),
    ]
    db.session.execute(
        order_items.insert(),
        [
            {"order_id": o.id, "product_id": pr.id, "quantity": q, "price": price}
            for o, pr, q, price in items
        ],
    )

    # --- payments (order 2 dibayar dua kali) ---
    now = datetime.now()
    db.session.add_all(
        [
            Payment(order_id=o1.id, amount=380000, method="transfer bank", paid_at=now - timedelta(days=5)),
            Payment(order_id=o2.id, amount=400000, method="transfer bank", paid_at=now - timedelta(days=4)),
            Payment(order_id=o2.id, amount=350000, method="e-wallet", paid_at=now - timedelta(days=3)),
            Payment(order_id=o3.id, amount=275000, method="e-wallet", paid_at=now - timedelta(days=10)),
            Payment(order_id=o5.id, amount=395000, method="kartu kredit", paid_at=now - timedelta(days=1)),
        ]
    )

    db.session.commit()
    click.echo("Seed selesai: 6 users, 4 kategori, 10 produk, 6 order, 10 order_items, 5 payments.")
