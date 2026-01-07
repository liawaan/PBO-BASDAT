# 🗂️ STRUKTUR PROJECT - PENJELASAN LENGKAP

## 📋 Overview

Project ini telah direorganisasi menjadi struktur modular yang mengikuti best practice Flask application. Semua file telah dipisahkan berdasarkan fungsinya untuk memudahkan maintenance dan development.

---

## 📁 Penjelasan Setiap Folder

### 1️⃣ **config/** - Konfigurasi Aplikasi
```
config/
├── __init__.py          # Package marker
└── database.py          # Database & server configuration
```

**Isi:**
- `DB_CONFIG`: Konfigurasi MySQL (host, user, password, database)
- `SERVER_CONFIG`: Konfigurasi Flask server (host, port, debug)
- `PARKING_SETTINGS`: Settings sistem parkir (saldo default, auto-register, dll)

**Kegunaan:** Satu tempat untuk semua konfigurasi, mudah diubah tanpa edit kode

---

### 2️⃣ **models/** - Database Layer
```
models/
├── __init__.py          # Package marker
└── database.py          # Database functions & queries
```

**Isi:**
- `get_db_connection()`: Membuat koneksi ke MySQL
- `execute_query()`: Execute SQL queries dengan error handling
- `get_parking_capacity()`: Ambil data kapasitas parkir
- `check_parking_availability()`: Cek ketersediaan slot

**Kegunaan:** Semua interaksi database ada disini, pisah logic dari routes

---

### 3️⃣ **routes/** - API Endpoints
```
routes/
├── __init__.py              # Package marker
├── card_routes.py           # Card management APIs
├── parking_routes.py        # Parking session APIs
└── dashboard_routes.py      # Dashboard & statistics APIs
```

**card_routes.py:**
- `GET /api/cards` - List semua kartu
- `POST /api/cards/add` - Tambah kartu baru
- `GET /api/cards/<uid>` - Detail kartu
- `POST /api/cards/<uid>/topup` - Top up saldo

**parking_routes.py:**
- `POST /api/check_card` - Validasi kartu (entry/exit)
- `POST /api/record_entry` - Catat entry
- `POST /api/record_exit` - Catat exit & bayar

**dashboard_routes.py:**
- `GET /api/dashboard` - Data dashboard lengkap
- `GET /api/statistics` - Statistik bulanan/harian

**Kegunaan:** Pisah API berdasarkan fungsi, mudah dikembangkan

---

### 4️⃣ **utils/** - Helper Functions
```
utils/
├── __init__.py          # Package marker
└── helpers.py           # Utility functions
```

**Isi:**
- `log_activity()`: Logging aktivitas ke database
- `calculate_parking_cost_manual()`: Hitung biaya parkir

**Kegunaan:** Fungsi-fungsi yang dipakai berulang kali

---

### 5️⃣ **static/** - Assets Statis
```
static/
├── css/
│   └── dashboard.css    # Stylesheet dashboard
└── js/
    └── dashboard.js     # JavaScript dashboard
```

**Kegunaan:** Semua CSS, JS, images dipisah dari HTML, mengikuti best practice web development

---

### 6️⃣ **templates/** - HTML Templates
```
templates/
├── index.html           # Landing page API
└── dashboard.html       # Monitoring dashboard
```

**Kegunaan:** Flask render templates dari folder ini menggunakan `render_template()`

---

### 7️⃣ **esp32/** - Hardware Code
```
esp32/
├── README.md            # Dokumentasi ESP32
├── main_entry.py        # Controller pintu masuk
└── main_exit.py         # Controller pintu keluar
```

**Kegunaan:** Kode MicroPython untuk ESP32 terpisah dari backend

---

## 🔄 Alur Request

```
1. Browser/ESP32 → Request ke Flask Server
          ↓
2. app_new.py → Route di routes/
          ↓
3. Route → Call function di models/ atau utils/
          ↓
4. models/ → Execute query ke MySQL
          ↓
5. Response ← Kembali ke client
```

---

## 📊 Perbandingan: Old vs New

### ❌ **app.py (OLD)** - Monolithic
```python
# Semua jadi satu file (800+ lines)
app.py
├── Config (hardcoded)
├── Database functions
├── Helper functions
├── 15+ routes
├── Error handlers
└── HTML inline
```

**Masalah:**
- ❌ Susah dibaca (terlalu panjang)
- ❌ Sulit maintenance
- ❌ Tidak modular
- ❌ Config tercampur code

### ✅ **app_new.py (NEW)** - Modular
```python
# Terpisah berdasarkan fungsi
app_new.py (150 lines)
├── Import modules
├── Register blueprints
├── Basic routes
└── Error handlers

+ config/database.py
+ models/database.py
+ utils/helpers.py
+ routes/*.py
```

**Keuntungan:**
- ✅ Clean & organized
- ✅ Easy to maintain
- ✅ Scalable
- ✅ Reusable code
- ✅ Best practice

---

## 🎯 Cara Kerja Modular Architecture

### 1. **Dependency Injection**
```python
# app_new.py
def execute_query_wrapper(query, params=None, ...):
    return execute_query(DB_CONFIG, query, params, ...)

# Inject ke routes
parking_bp = init_parking_routes(execute_query_wrapper, ...)
```

### 2. **Blueprint Registration**
```python
# Routes didefinisikan di file terpisah
# Lalu di-register ke app utama
app.register_blueprint(parking_bp, url_prefix='/api')
```

### 3. **Configuration Management**
```python
# Import config dari satu tempat
from config.database import DB_CONFIG, PARKING_SETTINGS
```

---

## 📝 Kesimpulan

Struktur baru ini:
1. **Lebih rapi** - Setiap file punya tanggung jawab jelas
2. **Mudah dikembangkan** - Tinggal tambah file baru di routes/
3. **Professional** - Mengikuti Flask best practices
4. **Maintainable** - Mudah debug dan update
5. **Scalable** - Siap untuk project besar

---

## 🚀 Next Steps

1. Jalankan MySQL server
2. Test `python app_new.py`
3. Buka http://localhost:5000/dashboard
4. Update ESP32 dengan IP server baru
5. Happy coding! 🎉
