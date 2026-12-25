from .extensions import db

# ---------------------------------------------------------------------------
# Tabel asosiasi many-to-many: orders <-> products (mirror order_items Checkpoint 1)
# Ada kolom tambahan (id, quantity, price), jadi isinya diisi lewat
# order_items.insert(), bukan lewat relationship.
# ---------------------------------------------------------------------------
order_items = db.Table(
    "order_items",
    db.Column("id", db.Integer, primary_key=True),
    db.Column(
        "order_id",
        db.Integer,
        db.ForeignKey("orders.id", ondelete="CASCADE"),
        nullable=False,
    ),
    db.Column("product_id", db.Integer, db.ForeignKey("products.id"), nullable=False),
    db.Column("quantity", db.Integer, nullable=False),
    db.Column("price", db.Numeric(10, 2), nullable=False),
    db.CheckConstraint("quantity > 0", name="ck_order_items_quantity_positive"),
    db.CheckConstraint("price >= 0", name="ck_order_items_price_nonneg"),
)


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, server_default=db.func.now())
    role = db.Column(db.String(20), nullable=False, server_default="buyer")

    # === TAHAP MIGRASI ROLE: tambahkan baris ini SETELAH migrasi awal ===
    #role = db.Column(db.String(20), nullable=False, server_default="buyer")

    # === TAHAP RELATIONSHIP: tambahkan dua baris ini di commit terakhir ===
    products = db.relationship("Product", back_populates="seller")
    orders = db.relationship("Order", back_populates="user")

    def to_dict(self):
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "role": self.role,  # TAHAP MIGRASI ROLE: tambahkan baris ini juga
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Category(db.Model):
    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)

    # TAHAP RELATIONSHIP
    products = db.relationship("Product", back_populates="category")

    def to_dict(self, include_products=False):
        data = {"id": self.id, "name": self.name}
        if include_products:
            data["products"] = [p.to_dict() for p in self.products]
        return data


class Product(db.Model):
    __tablename__ = "products"
    __table_args__ = (
        db.CheckConstraint("price >= 0", name="ck_products_price_nonneg"),
        db.CheckConstraint("stock >= 0", name="ck_products_stock_nonneg"),
    )

    id = db.Column(db.Integer, primary_key=True)
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=False)
    seller_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    name = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)
    price = db.Column(db.Numeric(10, 2), nullable=False)
    stock = db.Column(db.Integer, nullable=False, server_default="0")
    created_at = db.Column(db.DateTime, nullable=False, server_default=db.func.now())

    # TAHAP RELATIONSHIP
    category = db.relationship("Category", back_populates="products")
    seller = db.relationship("User", back_populates="products")
    orders = db.relationship("Order", secondary=order_items, viewonly=True)

    def to_dict(self):
        return {
            "id": self.id,
            "category_id": self.category_id,
            "category_name": self.category.name if self.category else None,
            "seller_id": self.seller_id,
            "seller_username": self.seller.username if self.seller else None,
            "name": self.name,
            "description": self.description,
            "price": float(self.price) if self.price is not None else None,
            "stock": self.stock,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Order(db.Model):
    __tablename__ = "orders"
    __table_args__ = (
        db.CheckConstraint("total >= 0", name="ck_orders_total_nonneg"),
        db.CheckConstraint(
            "status IN ('pending', 'paid', 'shipped', 'completed', 'cancelled')",
            name="ck_orders_status_valid",
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    total = db.Column(db.Numeric(10, 2), nullable=False)
    status = db.Column(db.String(20), nullable=False, server_default="pending")
    created_at = db.Column(db.DateTime, nullable=False, server_default=db.func.now())

    # TAHAP RELATIONSHIP
    user = db.relationship("User", back_populates="orders")
    products = db.relationship("Product", secondary=order_items, viewonly=True)
    payments = db.relationship("Payment", back_populates="order")

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "buyer_username": self.user.username if self.user else None,
            "total": float(self.total) if self.total is not None else None,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Payment(db.Model):
    """Tidak diminta di scope Checkpoint 2, tapi ada di schema Checkpoint 1.
    Dipertahankan supaya struktur database tetap sama. Boleh dihapus kalau tidak mau."""

    __tablename__ = "payments"
    __table_args__ = (db.CheckConstraint("amount > 0", name="ck_payments_amount_positive"),)

    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(
        db.Integer,
        db.ForeignKey("orders.id", ondelete="RESTRICT", name="fk_payments_order"),
        nullable=False,
    )
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    method = db.Column(db.String(30), nullable=False)
    paid_at = db.Column(db.DateTime, nullable=False, server_default=db.func.now())

    # TAHAP RELATIONSHIP
    order = db.relationship("Order", back_populates="payments")