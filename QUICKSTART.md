# 📊 QUICK START GUIDE

## 🚀 Langkah Cepat untuk Memulai

### 1️⃣ Install Dependencies
```bash
pip install flask flask-cors mysql-connector-python
```

### 2️⃣ Setup MySQL
```bash
# Pastikan MySQL running di port 3306
# Import database schema
mysql -u root -p < parking_system.sql
```

### 3️⃣ Edit Konfigurasi
Buka `config/database.py`:
```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',  # ← ISI PASSWORD MYSQL ANDA
    'database': 'parking_system',
    'port': 3306
}
```

### 4️⃣ Jalankan Server
```bash
python app_new.py
```

### 5️⃣ Buka Dashboard
```
Browser: http://localhost:5000/dashboard
```

---

## 📡 Test API dengan curl

### Health Check
```bash
curl http://localhost:5000/health
```

### Get All Cards
```bash
curl http://localhost:5000/api/cards
```

### Check Card (Entry)
```bash
curl -X POST http://localhost:5000/api/check_card \
  -H "Content-Type: application/json" \
  -d "{\"card_uid\":\"ABC123\",\"action\":\"entry\",\"gate_id\":\"ENTRY\"}"
```

### Dashboard Data
```bash
curl http://localhost:5000/api/dashboard
```

---

## 🔧 Struktur Singkat

```
📂 config/        → Konfigurasi (DB, server)
📂 models/        → Database functions
📂 routes/        → API endpoints
📂 utils/         → Helper functions
📂 static/        → CSS, JS, images
📂 templates/     → HTML files
📂 esp32/         → ESP32 MicroPython
📄 app_new.py     → Main application ✅
📄 README.md      → Dokumentasi lengkap
```

---

## 🎯 URL Penting

| URL | Deskripsi |
|-----|-----------|
| http://localhost:5000 | API Landing Page |
| http://localhost:5000/dashboard | Monitoring Dashboard |
| http://localhost:5000/health | Health Check |
| http://localhost:5000/api/cards | Get All Cards |
| http://localhost:5000/api/dashboard | Dashboard Data (JSON) |

---

## 📝 Files Penting

| File | Fungsi | Edit? |
|------|--------|-------|
| `app_new.py` | Main app | ❌ Jarang |
| `config/database.py` | Konfigurasi | ✅ Sering |
| `routes/*.py` | API endpoints | ✅ Untuk tambah fitur |
| `static/css/dashboard.css` | Styles | ✅ Untuk ubah tampilan |
| `static/js/dashboard.js` | Logic | ✅ Untuk tambah fitur |
| `templates/dashboard.html` | HTML | ✅ Untuk ubah layout |

---

## ⚠️ File Deprecated (JANGAN DIPAKAI)

- ❌ `app.py` → Gunakan `app_new.py`
- ❌ `dashboard.html` (root) → Gunakan `templates/dashboard.html`
- ❌ `main (pintu masuk).py` → Gunakan `esp32/main_entry.py`
- ❌ `main (pintu keluar).py` → Gunakan `esp32/main_exit.py`

---

## 🆘 Bantuan Cepat

### Server tidak jalan?
```bash
# Cek port 5000
netstat -ano | findstr :5000

# Kill process jika perlu
taskkill /PID <PID> /F
```

### Database error?
1. Pastikan MySQL running
2. Cek password di `config/database.py`
3. Pastikan database `parking_system` sudah dibuat

### Dashboard kosong?
1. Pastikan server running
2. Buka browser console (F12) cek error
3. Test API: `curl http://localhost:5000/api/dashboard`

---

## 📚 Dokumentasi Lengkap

- 📖 [README.md](README.md) - Overview lengkap
- 🗂️ [STRUCTURE_GUIDE.md](STRUCTURE_GUIDE.md) - Penjelasan struktur
- 🔄 [MIGRATION_GUIDE.md](MIGRATION_GUIDE.md) - Cara migrasi dari old ke new

---

**Happy Coding! 🎉**
