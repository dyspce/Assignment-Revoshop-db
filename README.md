# RevoShop

Backend toko online RevoShop dengan PostgreSQL (Checkpoint 1) dan Flask + SQLAlchemy + Flask-Migrate (Checkpoint 2), modul Backend Development.

## Tabel
`users`, `categories`, `products`, `orders`, `order_items`, `payments`

## Checkpoint 1: Database dengan file SQL

1. Install PostgreSQL dan pastikan service berjalan.
2. Buat database:
   ```bash
   psql -U postgres -c "CREATE DATABASE revoshop_db;"
   ```
3. Jalankan file SQL berurutan:
   ```bash
   psql -U postgres -d revoshop_db -f schema.sql
   psql -U postgres -d revoshop_db -f seed.sql
   psql -U postgres -d revoshop_db -f queries.sql
   ```
4. Cek hasilnya:
   ```bash
   psql -U postgres -d revoshop_db -c "\dt"
   ```

`schema.sql` bisa dijalankan ulang kapan saja karena menghapus tabel lama terlebih dahulu.

## Checkpoint 2: Flask, SQLAlchemy, dan Flask-Migrate

Struktur tabel pada Checkpoint 2 dibuat oleh migrasi Flask-Migrate, bukan oleh `schema.sql`. 

```bash
psql -U postgres -d revoshop_db -c "DROP TABLE IF EXISTS payments, order_items, orders, products, categories, users CASCADE;"
```

### Struktur proyek
```
revoshop-db/
├── app/
│   ├── __init__.py        # create_app (Flask, SQLAlchemy, blueprint)
│   ├── extensions.py      # objek db dan migrate
│   ├── models.py          # User, Category, Product, Order, Payment, order_items
│   ├── seed.py            # perintah `flask seed`
│   └── routes/
│       ├── products.py    # GET /products, GET /products/<id> (hardcoded)
│       └── users.py       # POST /register, GET /users/<id>
├── migrations/            # riwayat Flask-Migrate (termasuk penambahan kolom role)
├── docs/                  # gambar ERD
├── config.py              # konfigurasi (SQLALCHEMY_DATABASE_URI dari .env)
├── run.py
├── requirements.txt
├── .env.example
└── schema.sql, seed.sql, queries.sql   # Checkpoint 1
```

### Menjalankan

1. Buat virtual environment dan install dependency:
   ```bash
   python -m venv venv
   venv\Scripts\activate          # Windows (PowerShell/CMD)
   source venv/Scripts/activate   # Git Bash
   pip install -r requirements.txt
   ```
2. Salin `.env.example` menjadi `.env`, lalu isi password PostgreSQL pada `SQLALCHEMY_DATABASE_URI`:
   ```
   SQLALCHEMY_DATABASE_URI=postgresql+psycopg2://postgres:PASSWORD@localhost:5432/revoshop_db
   ```
   Kalau password mengandung karakter khusus, encode dulu (misalnya `@` menjadi `%40`).
3. Pastikan database `revoshop_db` sudah ada (lihat langkah 2 Checkpoint 1).
4. Terapkan migrasi dan isi data sample:
   ```bash
   flask --app run db upgrade
   flask --app run seed
   ```
   Data sample sama dengan `seed.sql` Checkpoint 1: 6 user, 4 kategori, 10 produk, 6 order, 10 order_items, dan 5 payment. Password semua user sample adalah `password123`.
5. Jalankan server:
   ```bash
   flask --app run run --debug
   ```

### Endpoint

| Method | URL | Keterangan |
|---|---|---|
| GET | `/products` | Daftar produk (data hardcoded) |
| GET | `/products/<id>` | Detail produk, 404 kalau tidak ada |
| POST | `/register` | Buat user baru (`username`, `email`, `password`) |
| GET | `/users/<id>` | Ambil user berdasarkan id, 404 kalau tidak ada |
| GET | `/health/db` | Cek koneksi ke `revoshop_db` |

Contoh body `POST /register`:
```json
{
  "username": "tono",
  "email": "tono@revoshop.test",
  "password": "rahasia123"
}
```
Aturan validasi `POST /register`:
- `username`, `email`, dan `password` wajib berupa teks
- `username` maksimal 80 karakter
- `email` harus berformat valid (contoh: `nama@domain.com`)
- `password` minimal 8 dan maksimal 128 karakter

### Migrasi
- `initial schema`: membuat tabel `users`, `categories`, `products`, `orders`, `order_items`, dan `payments`.
- `add role column to users`: menambah kolom `role` (default `buyer`) tanpa mengubah baris yang sudah ada.

Perintah yang dipakai untuk membuat migrasi baru:
```bash
flask --app run db migrate -m "pesan migrasi"
flask --app run db upgrade
```

### Relasi antar model
- `order_items` adalah tabel asosiasi (`db.Table`) yang menghubungkan `orders` dan `products` secara many-to-many, dengan kolom tambahan `quantity` dan `price`.
- Satu `user` bisa menjadi penjual banyak `product` (`products.seller_id`) dan pemilik banyak `order`.
- Satu `category` memiliki banyak `product`, dan satu `order` bisa memiliki beberapa `payment`.

## ERD

```mermaid
erDiagram
    users ||--o{ products : "seller_id"
    users ||--o{ orders : "user_id"
    categories ||--o{ products : "category_id"
    orders ||--o{ order_items : "order_id"
    products ||--o{ order_items : "product_id"
    orders ||--o{ payments : "order_id"

    users {
        int id PK
        varchar username
        varchar email
        varchar password_hash
        varchar role
        timestamp created_at
    }
    categories {
        int id PK
        varchar name
    }
    products {
        int id PK
        int category_id FK
        int seller_id FK
        varchar name
        text description
        numeric price
        int stock
        timestamp created_at
    }
    orders {
        int id PK
        int user_id FK
        numeric total
        varchar status
        timestamp created_at
    }
    order_items {
        int id PK
        int order_id FK
        int product_id FK
        int quantity
        numeric price
    }
    payments {
        int id PK
        int order_id FK
        numeric amount
        varchar method
        timestamp paid_at
    }
```

## Verifikasi many-to-many: order_items

Tabel `order_items` adalah tabel asosiasi (`db.Table`) antara `orders` dan `products`. Satu order bisa berisi beberapa produk, dan satu produk bisa muncul di beberapa order. Data sample dari `flask --app run seed` membuat order 1, 3, 4, dan 5 masing-masing terhubung ke dua produk.

Query untuk membuktikannya (jalankan di pgAdmin atau psql):

```sql
SELECT o.id AS order_id, p.name AS product, oi.quantity, oi.price
FROM order_items oi
JOIN orders o ON o.id = oi.order_id
JOIN products p ON p.id = oi.product_id
ORDER BY o.id, p.id;
```
