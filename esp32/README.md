# ============================================
# ESP32 FILES - README
# ============================================

## File ESP32 untuk Sistem Parkir

Folder ini berisi kode MicroPython untuk ESP32 yang mengontrol pintu masuk dan keluar parkir.

### Files:
- `main_entry.py` - Kode untuk ESP32 Pintu Masuk
- `main_exit.py` - Kode untuk ESP32 Pintu Keluar

### Upload ke ESP32:
1. Install Thonny IDE atau esptool
2. Koneksi ESP32 via USB
3. Upload file sebagai `main.py` di ESP32

### Hardware yang Dibutuhkan:
- ESP32 DevKit (2 unit)
- MFRC522 RFID Reader (2 unit)
- Servo SG90 (2 unit)
- HC-SR04 Ultrasonic Sensor (2 unit)

### Library yang Dibutuhkan:
- mfrc522.py
- hc_sr04.py
- sg90.py

### Konfigurasi:
Edit di setiap file:
- WIFI_SSID
- WIFI_PASSWORD
- SERVER_URL (sesuaikan dengan IP server Anda)
