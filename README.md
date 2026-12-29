# RevoShop

Backend toko online RevoShop: database PostgreSQL (Checkpoint 1), API Flask + SQLAlchemy + Flask-Migrate (Checkpoint 2), dan CRUD penuh untuk products, categories, orders, serta auth sederhana (Checkpoint 3), modul Backend Development.

## Overview

RevoShop adalah backend REST API untuk toko online sederhana. Pembeli bisa mendaftar, login, melihat produk dan kategori, lalu membuat order yang berisi satu atau lebih produk. Penjual (user juga) memiliki produk yang mereka jual. Semua data disimpan di PostgreSQL dan diakses lewat SQLAlchemy ORM, dengan struktur skema yang dikelola oleh Flask-Migrate supaya perubahannya tercatat dan bisa diterapkan ulang di komputer mana pun.

## Features implemented

- **Full CRUD** untuk tiga modul utama: **products**, **categories**, dan **orders** (Create, Read, Update, Delete lewat HTTP method POST/GET/PUT/DELETE).
- **Relasi many-to-many** antara `orders` dan `products` lewat tabel asosiasi `order_items`, yang juga menyimpan `quantity` dan `price` saat order dibuat (harga dikunci di waktu itu, tidak berubah walau harga produk kemudian berubah).
- **Validasi input** di setiap endpoint yang menerima body (register, login, products, categories, orders), terpusat di `app/validation.py`: cek tipe data, field wajib, panjang teks, format email, dan nilai numerik yang masuk akal (harga tidak boleh negatif, kuantitas minimal 1, dan seterusnya).
- **Error handling** dengan `try/except` di setiap operasi tulis ke database (`IntegrityError`), supaya pelanggaran constraint (data duplikat, foreign key yang tidak ada) menghasilkan respons JSON yang rapi (409/422), bukan error 500 polos.
- **Deletion guard**: `DELETE /products/<id>` ditolak (409) kalau produk itu masih terhubung ke order berstatus aktif (`pending`, `paid`, atau `shipped`). Sebagai pengaman tambahan, `DELETE /categories/<id>` juga ditolak kalau kategori masih punya produk, dan `DELETE /orders/<id>` ditolak kalau order sudah punya payment (mengikuti constraint `ON DELETE RESTRICT` dari Checkpoint 1).
- **Automated test** dengan pytest untuk seluruh endpoint dan untuk migrasi database, dijalankan di database PostgreSQL terpisah supaya data kerja (`revoshop_db`) tidak ikut terhapus saat tes berjalan.
- **Login sederhana** (`POST /auth/login`) tanpa session/token: client mengirim `user_id` di body/query param untuk endpoint yang butuh identitas pengguna (`POST /orders`, `GET /orders`), mengikuti pola yang sama seperti endpoint POST/PUT lainnya.

## Technologies used

- **Flask** — web framework
- **SQLAlchemy** (lewat Flask-SQLAlchemy) — ORM
- **Flask-Migrate** (Alembic) — migrasi skema database
- **PostgreSQL** — database
- **pgAdmin** — GUI untuk memeriksa database secara lokal
- **pytest** — automated test
- **python-dotenv** — memuat konfigurasi dari file `.env`
- **gunicorn** — WSGI server untuk menjalankan aplikasi di production
- **Locust** — load testing (alur GET products → GET product → POST order → GET order)
- **[ISI: nama platform deployment, mis. Render / Railway]** — hosting API dan database production

## How to run locally

1. Clone repo ini, lalu masuk ke foldernya:
   ```bash
   git clone <url-repo-ini>
   cd revoshop-db
   ```
2. Buat virtual environment dan install dependency:
   ```bash
   python -m venv venv
   venv\Scripts\activate          # Windows (PowerShell/CMD)
   source venv/Scripts/activate   # Git Bash
   pip install -r requirements.txt
   ```
3. Salin `.env.example` menjadi `.env`, lalu isi password PostgreSQL pada `SQLALCHEMY_DATABASE_URI`:
   ```
   SQLALCHEMY_DATABASE_URI=postgresql+psycopg2://postgres:PASSWORD@localhost:5432/revoshop_db
   ```
   Kalau password mengandung karakter khusus, encode dulu (misalnya `@` menjadi `%40`).
4. Buat database:
   ```bash
   psql -U postgres -c "CREATE DATABASE revoshop_db;"
   ```
5. Terapkan migrasi dan isi data sample:
   ```bash
   flask --app run db upgrade
   flask --app run seed
   ```
   Data sample: 6 user, 4 kategori, 10 produk, 6 order, 10 order_items, dan 5 payment. Password semua user sample adalah `password123`.
6. Jalankan server:
   ```bash
   flask --app run run --debug
   ```
   API bisa diakses di `http://127.0.0.1:5000`.

## Struktur proyek
```
revoshop-db/
├── app/
│   ├── __init__.py        # create_app (Flask, SQLAlchemy, blueprint)
│   ├── extensions.py      # objek db dan migrate
│   ├── models.py          # User, Category, Product, Order, Payment, order_items
│   ├── validation.py      # validasi input semua modul
│   ├── seed.py            # perintah `flask seed`
│   └── routes/
│       ├── products.py    # CRUD products
│       ├── categories.py  # CRUD categories
│       ├── orders.py      # CRUD orders + order_items
│       ├── users.py       # POST /users (register), GET /users/<id>
│       └── auth.py        # POST /auth/login
├── migrations/            # riwayat Flask-Migrate
├── tests/                 # automated test pytest
├── docs/                  # gambar ERD, screenshot bukti
├── config.py              # konfigurasi (SQLALCHEMY_DATABASE_URI, TEST_DATABASE_URI)
├── locustfile.py          # load test opsional (Locust)
├── pytest.ini
├── run.py
├── requirements.txt
├── .env.example
└── schema.sql, seed.sql, queries.sql   # Checkpoint 1
```

## Endpoint

| Method | URL | Keterangan |
|---|---|---|
| POST | `/users` | Register user baru (`username`, `email`, `password`) |
| GET | `/users/<id>` | Ambil user berdasarkan id, 404 kalau tidak ada |
| POST | `/auth/login` | Login (`username` atau `email`, plus `password`) |
| GET | `/products` | Daftar semua produk |
| GET | `/products/<id>` | Detail satu produk, 404 kalau tidak ada |
| POST | `/products` | Buat produk baru |
| PUT | `/products/<id>` | Update sebagian/seluruh field produk |
| DELETE | `/products/<id>` | Hapus produk, diblokir (409) kalau ada order aktif |
| GET | `/categories` | Daftar semua kategori |
| GET | `/categories/<id>` | Detail kategori beserta daftar produknya |
| POST | `/categories` | Buat kategori baru |
| PUT | `/categories/<id>` | Update kategori |
| DELETE | `/categories/<id>` | Hapus kategori, diblokir (409) kalau masih punya produk |
| POST | `/orders` | Buat order baru (`user_id`, `items`: daftar `product_id` dan `quantity`) |
| GET | `/orders?user_id=<id>` | Daftar order milik satu user |
| GET | `/orders/<id>` | Detail order beserta `order_items` dan nama produk |
| DELETE | `/orders/<id>` | Hapus order, diblokir (409) kalau sudah punya payment |
| GET | `/health/db` | Cek koneksi ke database |

Contoh body `POST /users`:
```json
{
  "username": "tono",
  "email": "tono@revoshop.test",
  "password": "rahasia123"
}
```

Contoh body `POST /orders`:
```json
{
  "user_id": 3,
  "items": [
    {"product_id": 1, "quantity": 1},
    {"product_id": 4, "quantity": 2}
  ]
}
```

### Aturan validasi

**Register (`POST /users`)**
- `username`, `email`, `password` wajib berupa teks
- `username` maksimal 80 karakter
- `email` harus berformat valid (contoh: `nama@domain.com`)
- `password` minimal 8 dan maksimal 128 karakter

**Produk (`POST`/`PUT /products`)**
- `name` wajib diisi, maksimal 150 karakter
- `price` wajib angka, tidak boleh negatif
- `stock` wajib bilangan bulat, tidak boleh negatif
- `category_id` dan `seller_id` harus menunjuk ke data yang ada

**Kategori (`POST`/`PUT /categories`)**
- `name` wajib diisi, maksimal 100 karakter, dan unik

**Order (`POST /orders`)**
- `user_id` wajib menunjuk ke user yang ada
- `items` wajib diisi minimal satu, tiap item punya `product_id` (harus ada) dan `quantity` (bilangan bulat positif)

## Automated tests

Tes memakai database PostgreSQL **terpisah** (`revoshop_test_db`), supaya data di `revoshop_db` tidak ikut terhapus saat tes berjalan (fixture mengosongkan tabel sebelum tiap tes).

1. Buat database tes sekali saja:
   ```bash
   psql -U postgres -c "CREATE DATABASE revoshop_test_db;"
   ```
2. Tambahkan baris ini di `.env` (nama database beda dari `SQLALCHEMY_DATABASE_URI`):
   ```
   TEST_DATABASE_URI=postgresql+psycopg2://postgres:PASSWORD@localhost:5432/revoshop_test_db
   ```
3. Jalankan:
   ```bash
   pytest -v
   ```
   Migrasi diterapkan otomatis ke `revoshop_test_db` oleh fixture `tests/conftest.py` sebelum tes pertama dijalankan.

Cakupan tes: register, login, CRUD products/categories/orders (termasuk kasus error dan deletion guard), serta verifikasi migrasi (semua tabel terbuat, kolom `role` ada).

## Migrasi
- `initial schema`: membuat tabel `users`, `categories`, `products`, `orders`, `order_items`, dan `payments`.
- `add role column to users`: menambah kolom `role` (default `buyer`) tanpa mengubah baris yang sudah ada.

Perintah untuk membuat migrasi baru:
```bash
flask --app run db migrate -m "pesan migrasi"
flask --app run db upgrade
```

## Relasi antar model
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


## Deployment

API dan database RevoShop di-deploy ke **[ISI: nama platform]**.

- **Live API**: `[ISI: URL API production, mis. https://revoshop-api.onrender.com]`
- **Database**: PostgreSQL terkelola di platform yang sama, dihubungkan lewat environment variable `SQLALCHEMY_DATABASE_URI` (atau `DATABASE_URL`, keduanya didukung oleh `config.py`).

### Cara deploy

1. Push repo ini ke GitHub (sudah).
2. Buat Web Service baru di Render, hubungkan ke repo ini.
3. Set environment variable di dashboard Render
   - `SQLALCHEMY_DATABASE_URI` (atau biarkan Render menyuntik `DATABASE_URL` dari database terkelolanya)
   - `SECRET_KEY` (string acak, jangan sama dengan yang dipakai lokal)
   - `FLASK_DEBUG=0`
4. Start command: `gunicorn run:app` (lihat `Procfile`).
5. Setelah live, jalankan migrasi sekali ke database production:
   ```bash
   flask --app run db upgrade
   ```
   (dijalankan dari komputer lokal dengan `SQLALCHEMY_DATABASE_URI` diarahkan sementara ke database production, atau lewat shell/console yang disediakan Render).
6. Jalankan `flask --app run seed` sekali kalau database production masih kosong dan perlu data contoh.

