# ESP32 PINTU MASUK PARKIR
# Upload sebagai main.py

from machine import Pin, SPI
import time
import network
import urequests

from mfrc522 import MFRC522
from hc_sr04 import HCSR04
from sg90 import SG90

# ===========================
# KONFIGURASI PIN
# ===========================
RFID_SCK  = 27
RFID_MOSI = 26
RFID_MISO = 25
RFID_RST  = 13
RFID_SDA  = 14

SERVO_PIN = 12
TRIG_PIN  = 5
ECHO_PIN  = 18

# ===========================
# WIFI & SERVER
# ===========================
WIFI_SSID     = "Indar Family 2"
WIFI_PASSWORD = "habiwaan23"
SERVER_URL    = "http://192.168.100.8:5000/api"

# ===========================
# SISTEM
# ===========================
GATE_ID = "ENTRY"
DISTANCE_THRESHOLD = 15  # cm

# ===========================
# INISIALISASI
# ===========================
print("\n=== SISTEM PARKIR - PINTU MASUK ===")

spi = SPI(2, baudrate=2500000, polarity=0, phase=0,
          sck=Pin(RFID_SCK), mosi=Pin(RFID_MOSI), miso=Pin(RFID_MISO))

rfid = MFRC522(spi, Pin(RFID_RST), Pin(RFID_SDA))
servo = SG90(SERVO_PIN)
ultrasonic = HCSR04(TRIG_PIN, ECHO_PIN)

servo.move_to(0)

# ===========================
# WIFI
# ===========================
def connect_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if not wlan.isconnected():
        print("[WIFI] Connecting...")
        wlan.connect(WIFI_SSID, WIFI_PASSWORD)
        for _ in range(20):
            if wlan.isconnected():
                break
            time.sleep(0.5)
    if wlan.isconnected():
        print("[OK] WiFi Connected:", wlan.ifconfig()[0])
        return True
    print("[ERROR] WiFi Failed")
    return False

# ===========================
# API
# ===========================
def send_to_server(endpoint, data):
    try:
        url = f"{SERVER_URL}/{endpoint}"
        response = urequests.post(url, json=data)
        result = response.json()
        response.close()
        return result
    except Exception as e:
        print("[SERVER ERROR]", e)
        return None

def check_card_entry(uid):
    return send_to_server("check_card", {
        "gate_id": GATE_ID,
        "card_uid": uid,
        "action": "entry"
    })

def record_entry(uid):
    return send_to_server("record_entry", {
        "gate_id": GATE_ID,
        "card_uid": uid,
        "entry_time": time.time()
    })

# ===========================
# GATE
# ===========================
def open_gate():
    print("[GATE] OPEN")
    servo.move_to(90)

def close_gate():
    print("[GATE] CLOSE")
    servo.move_to(0)

def wait_car_pass():
    while True:
        d = ultrasonic.measure()
        if d > DISTANCE_THRESHOLD or d == -1:
            break
        time.sleep(0.2)
    time.sleep(2)

# ===========================
# RFID
# ===========================
def read_rfid():
    stat, _ = rfid.request(rfid.REQIDL)
    if stat == rfid.OK:
        stat, uid = rfid.anticoll()
        if stat == rfid.OK:
            return "".join("%02X" % i for i in uid)
    return None

# ===========================
# MAIN
# ===========================
def main():
    connect_wifi()
    print("\n[SYSTEM READY] Scan kartu untuk MASUK\n")

    last_uid = ""
    last_time = 0

    while True:
        try:
            distance = ultrasonic.measure()

            if 0 < distance < DISTANCE_THRESHOLD:
                print("[DETECT] Mobil terdeteksi")

                uid = read_rfid()
                if uid:
                    now = time.ticks_ms()
                    if uid == last_uid and time.ticks_diff(now, last_time) < 3000:
                        continue

                    last_uid = uid
                    last_time = now

                    print("[RFID]", uid)

                    res = check_card_entry(uid)
                    if res and res.get("status") == "success":
                        print("[OK] Akses diterima")
                        open_gate()
                        record_entry(uid)
                        wait_car_pass()
                        close_gate()
                        print("[DONE] Mobil masuk\n")
                    else:
                        print("[DENIED]", res.get("message", "Unknown"))
                        time.sleep(2)

            time.sleep(0.1)

        except Exception as e:
            print("[ERROR]", e)
            time.sleep(1)

# ===========================
# RUN
# ===========================
main()
