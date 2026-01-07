# 🚗 Parking System - Sistem Parkir Otomatis

Sistem parkir otomatis berbasis RFID dengan monitoring real-time menggunakan Flask, MySQL, dan ESP32.

## 📁 Struktur Project

```
PBO-BASDAT/
│
├── app.py                      # [DEPRECATED] App versi lama
├── app_new.py                  # ✅ Main application (modular version)
│
├── config/                     # ⚙️ Konfigurasi
│   ├── __init__.py
│   └── database.py            # Database & server config
│
├── models/                     # 💾 Database models
│   ├── __init__.py
│   └── database.py            # Database helper functions
│
├── routes/                     # 🛣️ API Routes
│   ├── __init__.py
│   ├── card_routes.py         # Card management endpoints
│   ├── parking_routes.py      # Parking session endpoints
│   └── dashboard_routes.py    # Dashboard & statistics
│
├── utils/                      # 🔧 Utilities
│   ├── __init__.py
│   └── helpers.py             # Helper functions
│
├── static/                     # 📦 Static files
│   ├── css/
│   │   └── dashboard.css      # Dashboard styles
│   └── js/
│       └── dashboard.js       # Dashboard logic
│
├── templates/                  # 🎨 HTML templates
│   ├── index.html             # API landing page
│   └── dashboard.html         # Monitoring dashboard
│
├── database/                   # 🗄️ SQL Files
│   ├── README.md              # Database documentation
│   └── schema.sql             # Database schema & setup
│
├── esp32/                      # 📟 ESP32 MicroPython files
│   ├── README.md
│   ├── main_entry.py          # Entry gate controller
│   └── main_exit.py           # Exit gate controller
│
└── README.md                   # This file
```

## 🚀 Cara Menjalankan

### 1. Setup Database
```bash
# Import database schema ke MySQL
mysql -u root -p < database/schema.sql

# Atau via MySQL command line:
# mysql -u root -p
# source C:/User Private Files/PROJECT/PBO-BASDAT/database/schema.sql
```

### 2. Install Dependencies
```bash
pip install flask flask-cors mysql-connector-python
```

### 3. Konfigurasi
Edit file `config/database.py`:
```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',  # Ganti dengan password MySQL Anda
    'database': 'parking_system',
    'port': 3306
}
```

### 4. Jalankan Server
```bash
python app_new.py
```

Server akan berjalan di:
- 🌐 **API Server**: http://localhost:5000
- 📊 **Dashboard**: http://localhost:5000/dashboard
- 🏥 **Health Check**: http://localhost:5000/health

## 📡 API Endpoints

### Card Management
- `GET /api/cards` - Daftar semua kartu
- `POST /api/cards/add` - Tambah kartu baru
- `GET /api/cards/<uid>` - Detail kartu
- `POST /api/cards/<uid>/topup` - Top up saldo

### Parking Sessions
- `POST /api/check_card` - Validasi kartu (entry/exit)
- `POST /api/record_entry` - Catat kendaraan masuk
- `POST /api/record_exit` - Catat kendaraan keluar

### Dashboard & Statistics
- `GET /api/dashboard` - Data dashboard lengkap
- `GET /api/statistics` - Statistik parkir

## 🔧 Konfigurasi ESP32

1. Edit file di folder `esp32/`:
   - `main_entry.py` untuk pintu masuk
   - `main_exit.py` untuk pintu keluar

2. Update konfigurasi WiFi dan Server:
```python
WIFI_SSID = "Nama_WiFi_Anda"
WIFI_PASSWORD = "Password_WiFi"
SERVER_URL = "http://192.168.x.x:5000/api"  # IP komputer server
```

3. Upload ke ESP32 menggunakan Thonny IDE

## 🎯 Fitur Utama

- ✅ Auto-register kartu RFID baru
- ✅ Perhitungan biaya parkir otomatis
- ✅ Monitoring real-time kapasitas parkir
- ✅ Dashboard web responsive
- ✅ Log aktivitas lengkap
- ✅ Integrasi RFID, Servo, dan Ultrasonic Sensor

## 🛠️ Teknologi

- **Backend**: Flask (Python)
- **Database**: MySQL
- **Frontend**: HTML, CSS, JavaScript
- **Hardware**: ESP32, RFID MFRC522, Servo SG90, HC-SR04

## 📝 Catatan

- File `app.py` adalah versi lama (deprecated)
- Gunakan `app_new.py` untuk versi modular yang lebih rapi
- File lama (`dashboard.html`, `main (pintu masuk).py`, dll) masih ada untuk backup

## 👨‍💻 Author

Project PBO-BASDAT - Sistem Parkir Otomatis
