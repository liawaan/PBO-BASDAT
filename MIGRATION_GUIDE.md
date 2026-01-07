# 🔄 MIGRATION GUIDE - Dari Old ke New Structure

## 📌 Ringkasan Perubahan

Project telah direorganisasi dari **MONOLITHIC** (1 file besar) menjadi **MODULAR** (banyak file terstruktur).

---

## 📁 Struktur Baru

```
PBO-BASDAT/
│
├── 📄 app_new.py                 ✅ GUNAKAN INI (Modular version)
├── 📄 app.py                     ❌ DEPRECATED (Old monolithic)
├── 📄 dashboard.html             ❌ DEPRECATED (Moved to templates/)
├── 📄 main (pintu masuk).py      ❌ DEPRECATED (Moved to esp32/)
├── 📄 main (pintu keluar).py     ❌ DEPRECATED (Moved to esp32/)
│
├── 📂 config/                    ✅ BARU - Konfigurasi
│   ├── __init__.py
│   └── database.py               → DB & server config
│
├── 📂 models/                    ✅ BARU - Database layer
│   ├── __init__.py
│   └── database.py               → Database functions
│
├── 📂 routes/                    ✅ BARU - API endpoints
│   ├── __init__.py
│   ├── card_routes.py            → Card management APIs
│   ├── parking_routes.py         → Parking session APIs
│   └── dashboard_routes.py       → Dashboard & stats APIs
│
├── 📂 utils/                     ✅ BARU - Utilities
│   ├── __init__.py
│   └── helpers.py                → Helper functions
│
├── 📂 static/                    ✅ BARU - Assets statis
│   ├── css/
│   │   └── dashboard.css         → Styles dashboard
│   └── js/
│       └── dashboard.js          → Dashboard logic
│
├── 📂 templates/                 ✅ BARU - HTML templates
│   ├── index.html                → API landing page
│   └── dashboard.html            → Monitoring dashboard
│
└── 📂 esp32/                     ✅ BARU - Hardware code
    ├── README.md
    ├── main_entry.py             → Entry gate controller
    └── main_exit.py              → Exit gate controller
```

---

## 🔀 Mapping: Old → New

### 1. **app.py** → Dipecah menjadi:
```
app.py (800 lines)
    ↓
├── app_new.py (150 lines)        → Main app, register blueprints
├── config/database.py            → Konfigurasi
├── models/database.py            → Database functions
├── utils/helpers.py              → Helper functions
├── routes/card_routes.py         → /api/cards/*
├── routes/parking_routes.py      → /api/check_card, /api/record_*
└── routes/dashboard_routes.py    → /api/dashboard, /api/statistics
```

### 2. **dashboard.html** → Dipecah menjadi:
```
dashboard.html (inline CSS & JS)
    ↓
├── templates/dashboard.html      → HTML only
├── static/css/dashboard.css      → Styles
└── static/js/dashboard.js        → JavaScript logic
```

### 3. **ESP32 Files** → Dipindah ke folder:
```
main (pintu masuk).py   →  esp32/main_entry.py
main (pintu keluar).py  →  esp32/main_exit.py
```

---

## ⚙️ Cara Migrasi

### Langkah 1: Backup File Lama (Opsional)
```bash
# File lama masih ada, tidak perlu hapus
# Kalau mau backup:
mkdir backup_old
copy app.py backup_old/
copy dashboard.html backup_old/
copy "main (pintu masuk).py" backup_old/
copy "main (pintu keluar).py" backup_old/
```

### Langkah 2: Update Konfigurasi
Edit `config/database.py`:
```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'your_mysql_password',  # ← Ubah ini
    'database': 'parking_system',
    'port': 3306
}
```

### Langkah 3: Jalankan Server Baru
```bash
# JANGAN jalankan app.py lagi
# Gunakan app_new.py
python app_new.py
```

### Langkah 4: Test Endpoints
```bash
# Test health check
curl http://localhost:5000/health

# Test dashboard
# Buka browser: http://localhost:5000/dashboard
```

### Langkah 5: Update ESP32
Edit `esp32/main_entry.py` dan `esp32/main_exit.py`:
```python
# Update IP server jika berubah
SERVER_URL = "http://192.168.x.x:5000/api"  # Sesuaikan IP
```

---

## 🎯 Apa yang BERUBAH?

### ✅ Yang SAMA (Tidak berubah):
- Semua API endpoints masih sama
- Database schema tidak berubah
- Fungsionalitas sama persis
- Response format sama

### 🆕 Yang BARU:
- Struktur folder lebih rapi
- Code lebih modular
- Mudah dikembangkan
- Best practice Flask

### ❌ Yang DEPRECATED:
- File `app.py` → Ganti ke `app_new.py`
- File `dashboard.html` di root → Pakai `templates/dashboard.html`
- File ESP32 di root → Pakai `esp32/main_*.py`

---

## 📝 Checklist Migrasi

- [ ] Database MySQL running
- [ ] Update password di `config/database.py`
- [ ] Install dependencies: `pip install flask flask-cors mysql-connector-python`
- [ ] Test server: `python app_new.py`
- [ ] Dashboard bisa dibuka: http://localhost:5000/dashboard
- [ ] Test API endpoints dengan Postman/curl
- [ ] Update IP server di ESP32
- [ ] Upload code ESP32 baru
- [ ] Test entry & exit gate
- [ ] Monitoring dashboard real-time

---

## 🔥 Tips Development

### 1. Edit Konfigurasi
```python
# Edit di satu tempat: config/database.py
DB_CONFIG = {...}
```

### 2. Tambah Endpoint Baru
```python
# Buat file baru di routes/ atau edit yang ada
# Contoh: routes/report_routes.py

from flask import Blueprint
report_bp = Blueprint('report', __name__)

@report_bp.route('/report/monthly')
def monthly_report():
    return jsonify({'status': 'success'})

# Daftarkan di app_new.py
app.register_blueprint(report_bp, url_prefix='/api')
```

### 3. Edit Styles Dashboard
```css
/* Edit di: static/css/dashboard.css */
.stat-card {
    background: #fff;
    /* Tambah styles disini */
}
```

### 4. Edit Logic Dashboard
```javascript
// Edit di: static/js/dashboard.js
function loadDashboard() {
    // Tambah logic disini
}
```

---

## ❓ Troubleshooting

### Server tidak jalan?
```bash
# Pastikan dependencies terinstall
pip install flask flask-cors mysql-connector-python

# Cek apakah port 5000 sudah dipakai
netstat -ano | findstr :5000
```

### Database connection error?
```python
# Cek di config/database.py
# Pastikan MySQL running
# Pastikan password benar
```

### Dashboard tidak muncul?
```bash
# Pastikan folder templates/ dan static/ ada
# Cek di browser console ada error atau tidak
```

---

## 🎉 Selesai!

Project Anda sekarang lebih profesional dan mudah di-maintain! 

**File lama tidak perlu dihapus**, tapi gunakan **app_new.py** untuk development kedepannya.

Happy coding! 🚀
