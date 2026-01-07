# ============================================
# DATABASE CONFIGURATION
# ============================================

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'parking_system',
    'port': 3306
}

# ============================================
# SERVER CONFIGURATION
# ============================================

SERVER_CONFIG = {
    'host': '0.0.0.0',
    'port': 5000,
    'debug': True
}

# ============================================
# PARKING SYSTEM SETTINGS
# ============================================

PARKING_SETTINGS = {
    'default_balance': 100000,  # Saldo awal untuk kartu baru (Rp)
    'auto_register': True,       # Auto register kartu baru saat entry
    'distance_threshold': 15,    # Threshold jarak sensor (cm)
    'gate_open_time': 5000       # Waktu gate terbuka (ms)
}
