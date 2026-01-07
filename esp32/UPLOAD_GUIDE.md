# 🚀 PANDUAN UPLOAD ESP32 - SIAP PAKAI

## ✅ Checklist Sebelum Upload

### 1. Library ESP32 (Pastikan sudah ada di ESP32):
- ✅ `mfrc522.py` - RFID reader
- ✅ `hc_sr04.py` - Ultrasonic sensor  
- ✅ `sg90.py` - Servo motor

### 2. Hardware Wiring:
**RFID MFRC522:**
- SCK → GPIO 27
- MOSI → GPIO 26
- MISO → GPIO 25
- RST → GPIO 13
- SDA → GPIO 14

**Servo SG90:**
- Signal → GPIO 12
- VCC → 5V
- GND → GND

**HC-SR04:**
- TRIG → GPIO 5
- ECHO → GPIO 18
- VCC → 5V
- GND → GND

---

## ⚙️ WAJIB EDIT SEBELUM UPLOAD!

### 📱 Pintu Masuk (main_entry.py):

**Line 28-30:**
```python
WIFI_SSID     = "Nama_WiFi_Anda"      # ← GANTI INI
WIFI_PASSWORD = "Password_WiFi"       # ← GANTI INI
SERVER_URL    = "http://192.168.x.x:5000/api"  # ← GANTI IP SERVER
```

### 📱 Pintu Keluar (main_exit.py):

**Line 42-44:**
```python
WIFI_SSID = "Nama_WiFi_Anda"          # ← GANTI INI
WIFI_PASSWORD = "Password_WiFi"       # ← GANTI INI
SERVER_URL = "http://192.168.x.x:5000/api"  # ← GANTI IP SERVER
```

---

## 🖥️ Cara Mendapatkan IP Server:

**Di komputer yang menjalankan Flask:**
```bash
ipconfig
```
Cari "IPv4 Address" di network adapter yang aktif.

Contoh: `192.168.1.100`  
Maka `SERVER_URL = "http://192.168.1.100:5000/api"`

---

## 📤 Cara Upload ke ESP32:

### Metode 1: Via Thonny IDE (Recommended)
1. Buka Thonny IDE
2. Tools → Options → Interpreter
3. Pilih "MicroPython (ESP32)"
4. Pilih COM Port ESP32
5. Buka file `main_entry.py`
6. File → Save As → MicroPython device → Save as `main.py`
7. ESP32 akan auto-run saat reboot

### Metode 2: Via ampy
```bash
ampy --port COM3 put main_entry.py /main.py
```

### Metode 3: Via esptool + webrepl
Upload via WebREPL (jika sudah setup WiFi)

---

## 🔧 Test & Debug:

### 1. Cek Serial Monitor:
- Buka Serial Monitor (115200 baud)
- Tekan RST button di ESP32
- Harus muncul:
  ```
  === SISTEM PARKIR - PINTU MASUK ===
  [WIFI] Connecting to ...
  [OK] WiFi Connected!
  [SYSTEM READY] Scan kartu untuk MASUK
  ```

### 2. Test Koneksi Server:
- ESP32 harus connect ke WiFi yang sama dengan server
- Ping dari ESP32 ke server harus berhasil

### 3. Test Hardware:
- **RFID**: Tempelkan kartu, harus terdeteksi
- **Servo**: Harus bisa gerak 0° → 90° → 0°
- **Ultrasonic**: Dekatkan tangan, jarak harus muncul

---

## ⚠️ Troubleshooting:

### WiFi tidak connect:
- Cek SSID dan password benar
- Pastikan WiFi 2.4GHz (ESP32 tidak support 5GHz)
- Cek jarak ESP32 ke router

### Server error:
- Pastikan Flask server running: `python app.py`
- Cek IP server benar
- Ping dari ESP32 ke server

### RFID tidak baca:
- Cek wiring MFRC522
- Coba scan kartu lain
- Cek power supply (3.3V)

### Servo tidak gerak:
- Cek power supply (5V)
- Cek pin signal ke GPIO 12

### Ultrasonic tidak akurat:
- Jangan terlalu dekat/jauh
- Hindari obstacle di depan sensor

---

## 🎯 Alur Kerja ESP32:

### Pintu MASUK:
1. Deteksi mobil mendekat (HC-SR04 < 15cm)
2. Minta scan kartu RFID
3. Kirim ke server: `/api/check_card` (action: entry)
4. Jika valid → Buka gate (servo 90°)
5. Kirim ke server: `/api/record_entry`
6. Tunggu mobil lewat
7. Tutup gate (servo 0°)

### Pintu KELUAR:
1. Deteksi mobil mendekat
2. Scan kartu RFID
3. Kirim ke server: `/api/check_card` (action: exit)
4. Server hitung biaya parkir
5. Jika saldo cukup → Buka gate
6. Kirim ke server: `/api/record_exit` (potong saldo)
7. Tunggu mobil lewat
8. Tutup gate

---

## ✅ Siap Upload!

Setelah edit WiFi & Server URL:
1. Upload `main_entry.py` sebagai `main.py` di ESP32 Pintu Masuk
2. Upload `main_exit.py` sebagai `main.py` di ESP32 Pintu Keluar
3. Reboot ESP32
4. Monitor serial untuk debug
5. Test scan kartu!

**Happy Testing! 🎉**
