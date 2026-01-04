# ESP32 PINTU MASUK PARKIR
# Upload file ini ke ESP32 pertama sebagai main.py

from machine import Pin, SPI
import time
import network
import urequests
import ujson

# Import library
from mfrc522 import MFRC522
from hc_sr04 import HCSR04
from sg90 import SG90

# ===========================
# KONFIGURASI PIN
# ===========================
# RFID MFRC522
RFID_SCK = 27
RFID_MOSI = 26
RFID_MISO = 25
RFID_RST = 13
RFID_SDA = 14

# Servo SG90
SERVO_PIN = 12

# HC-SR04
TRIG_PIN = 5
ECHO_PIN = 18

# ===========================
# KONFIGURASI WIFI & SERVER
# ===========================
WIFI_SSID = "Indar Family"  # Ganti dengan nama WiFi
WIFI_PASSWORD = "bekasi23"  # Ganti dengan password WiFi
SERVER_URL = "http://192.168.56.1:5000/api"  # Ganti dengan IP server Anda

# ===========================
# KONFIGURASI SISTEM
# ===========================
GATE_ID = "ENTRANCE"  # ID untuk pintu masuk
DISTANCE_THRESHOLD = 15  # Jarak mobil terdeteksi (cm)
GATE_OPEN_TIME = 5000  # Waktu gate terbuka (ms)

# ===========================
# INISIALISASI HARDWARE
# ===========================
print("=" * 40)
print("SISTEM PARKIR - PINTU MASUK")
print("=" * 40)

# Inisialisasi SPI untuk RFID
spi = SPI(2, baudrate=2500000, polarity=0, phase=0, sck=Pin(RFID_SCK), mosi=Pin(RFID_MOSI), miso=Pin(RFID_MISO))

# Inisialisasi RFID
rfid = MFRC522(spi, Pin(RFID_RST), Pin(RFID_SDA))
print("[OK] RFID Initialized")

# Inisialisasi Servo
servo = SG90(SERVO_PIN)
servo.move_to(0)  # Posisi awal tertutup
print("[OK] Servo Initialized (Position: 0°)")

# Inisialisasi HC-SR04
ultrasonic = HCSR04(TRIG_PIN, ECHO_PIN)
print("[OK] HC-SR04 Initialized")

# ===========================
# KONEKSI WIFI
# ===========================
def connect_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    
    if not wlan.isconnected():
        print("\n[WIFI] Connecting to", WIFI_SSID)
        wlan.connect(WIFI_SSID, WIFI_PASSWORD)
        
        timeout = 0
        while not wlan.isconnected() and timeout < 20:
            print(".", end="")
            time.sleep(0.5)
            timeout += 1
        
        if wlan.isconnected():
            print("\n[OK] WiFi Connected!")
            print("[INFO] IP Address:", wlan.ifconfig()[0])
            return True
        else:
            print("\n[ERROR] WiFi Connection Failed!")
            return False
    else:
        print("[OK] WiFi Already Connected")
        print("[INFO] IP Address:", wlan.ifconfig()[0])
        return True

# ===========================
# FUNGSI API
# ===========================
def send_to_server(endpoint, data):
    """Mengirim data ke server"""
    try:
        url = f"{SERVER_URL}/{endpoint}"
        headers = {'Content-Type': 'application/json'}
        response = urequests.post(url, json=data, headers=headers)
        result = response.json()
        response.close()
        return result
    except Exception as e:
        print(f"[ERROR] Server communication: {e}")
        return None

def check_card_entry(card_uid):
    """Mengecek kartu untuk entry"""
    data = {
        "gate_id": GATE_ID,
        "card_uid": card_uid,
        "action": "entry"
    }
    return send_to_server("check_card", data)

def record_entry(card_uid):
    """Mencatat entry parkir"""
    data = {
        "gate_id": GATE_ID,
        "card_uid": card_uid,
        "entry_time": time.time()
    }
    return send_to_server("record_entry", data)

# ===========================
# FUNGSI GATE CONTROL
# ===========================
def open_gate():
    """Membuka gate (servo 90 derajat)"""
    print("[GATE] Opening...")
    servo.move_to(90)
    print("[GATE] Opened!")

def close_gate():
    """Menutup gate (servo 0 derajat)"""
    print("[GATE] Closing...")
    servo.move_to(0)
    print("[GATE] Closed!")

def wait_car_pass():
    """Menunggu mobil melewati gate"""
    print("[WAIT] Waiting for car to pass...")
    passed = False
    check_count = 0
    
    # Tunggu sampai jarak > threshold (mobil lewat)
    while not passed and check_count < 100:
        distance = ultrasonic.measure()
        if distance > DISTANCE_THRESHOLD or distance == -1:
            passed = True
        time.sleep_ms(200)
        check_count += 1
    
    if passed:
        print("[OK] Car passed!")
        time.sleep(2)  # Delay tambahan untuk safety
    else:
        print("[TIMEOUT] Car did not pass")

# ===========================
# FUNGSI RFID
# ===========================
def read_rfid():
    """Membaca RFID card"""
    (stat, tag_type) = rfid.request(rfid.REQIDL)
    if stat == rfid.OK:
        (stat, raw_uid) = rfid.anticoll()
        if stat == rfid.OK:
            card_uid = "".join(["%02X" % i for i in raw_uid])
            return card_uid
    return None

# ===========================
# MAIN LOOP
# ===========================
def main():
    # Koneksi WiFi
    if not connect_wifi():
        print("[WARNING] Running in offline mode")
    
    print("\n" + "=" * 40)
    print("SISTEM READY - SCAN KARTU UNTUK MASUK")
    print("=" * 40 + "\n")
    
    last_card = None
    last_card_time = 0
    
    while True:
        try:
            # Cek jarak mobil
            distance = ultrasonic.measure()
            
            # Jika ada mobil mendekat (jarak < threshold)
            if distance > 0 and distance < DISTANCE_THRESHOLD:
                print(f"\n[DETECT] Car detected! Distance: {distance:.1f} cm")
                print("[INFO] Please scan RFID card...")
                
                # Tunggu scan RFID
                card_scanned = False
                scan_timeout = 0
                
                while not card_scanned and scan_timeout < 50:  # 10 detik timeout
                    card_uid = read_rfid()
                    
                    if card_uid:
                        # Prevent double scan
                        current_time = time.ticks_ms()
                        if card_uid == last_card and time.ticks_diff(current_time, last_card_time) < 3000:
                            time.sleep_ms(200)
                            continue
                        
                        last_card = card_uid
                        last_card_time = current_time
                        
                        print(f"\n[RFID] Card UID: {card_uid}")
                        
                        # Cek ke server (jika online)
                        response = check_card_entry(card_uid)
                        
                        if response and response.get('status') == 'success':
                            print("[OK] Card Valid - Access Granted!")
                            
                            # Buka gate
                            open_gate()
                            
                            # Record entry ke database
                            record_entry(card_uid)
                            
                            # Tunggu mobil lewat
                            wait_car_pass()
                            
                            # Tutup gate
                            close_gate()
                            
                            print("[INFO] Entry completed!\n")
                            card_scanned = True
                        else:
                            print("[DENIED] Card Invalid or Parking Full!")
                            time.sleep(2)
                            card_scanned = True
                    
                    time.sleep_ms(200)
                    scan_timeout += 1
                
                if not card_scanned:
                    print("[TIMEOUT] No card scanned\n")
            
            time.sleep_ms(100)
            
        except KeyboardInterrupt:
            print("\n[STOP] System stopped by user")
            servo.move_to(0)
            break
        except Exception as e:
            print(f"[ERROR] {e}")
            time.sleep(1)

# ===========================
# JALANKAN PROGRAM
# ===========================
if __name__ == "__main__":
    main()