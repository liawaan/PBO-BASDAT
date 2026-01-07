# 📁 DATABASE FOLDER

Folder ini berisi file-file SQL untuk database parking system.

## 📄 Files

### 1. `schema.sql` - Database Schema
File utama yang berisi:
- ✅ CREATE DATABASE
- ✅ CREATE TABLES (6 tables)
- ✅ TRIGGERS (auto update occupied_slots)
- ✅ VIEWS (untuk reporting)
- ✅ STORED PROCEDURES
- ✅ DEFAULT DATA (tarif parkir)
- ✅ SAMPLE DATA (contoh kartu)

## 🚀 Cara Install Database

### Metode 1: Via MySQL Command Line
```bash
mysql -u root -p < database/schema.sql
```

### Metode 2: Via MySQL Workbench
1. Buka MySQL Workbench
2. Connect ke MySQL server
3. File → Open SQL Script
4. Pilih `schema.sql`
5. Execute (⚡ icon atau Ctrl+Shift+Enter)

### Metode 3: Via Command Line (Windows)
```bash
# Masuk ke MySQL
mysql -u root -p

# Di dalam MySQL prompt:
source C:/User Private Files/PROJECT/PBO-BASDAT/database/schema.sql
```

## 📊 Database Structure

### Tables:
1. **parking_cards** - Data kartu RFID
2. **parking_rates** - Tarif parkir
3. **parking_sessions** - Sesi parkir (entry/exit)
4. **transactions** - Transaksi pembayaran
5. **parking_capacity** - Kapasitas parkir
6. **system_logs** - Log aktivitas

### Views:
- `v_active_sessions` - Kendaraan yang sedang parkir
- `v_daily_revenue` - Pendapatan harian
- `v_card_summary` - Summary kartu & kunjungan

### Triggers:
- `after_parking_entry` - Auto update occupied_slots
- `after_parking_exit` - Auto update occupied_slots

### Stored Procedures:
- `sp_get_statistics` - Statistik parkir
- `sp_topup_card` - Top up saldo kartu

## ✅ Verifikasi Install

Setelah install, cek dengan query:
```sql
USE parking_system;
SHOW TABLES;
SELECT * FROM parking_rates;
SELECT * FROM parking_capacity;
```

## 🔧 Default Data

### Tarif Parkir:
- **Mobil**: Rp 5.000 (jam pertama), Rp 3.000 (jam berikutnya), Max Rp 50.000/hari
- **Motor**: Rp 2.000 (jam pertama), Rp 1.000 (jam berikutnya), Max Rp 20.000/hari
- **Truck**: Rp 10.000 (jam pertama), Rp 5.000 (jam berikutnya), Max Rp 100.000/hari

### Kapasitas:
- Total Slot: 100
- Occupied: 0 (akan update otomatis)
- Available: 100 (calculated)

### Sample Cards (untuk testing):
- ABC123456789 - John Doe (Mobil) - Saldo Rp 100.000
- DEF987654321 - Jane Smith (Motor) - Saldo Rp 50.000
- GHI111222333 - Bob Johnson (Mobil) - Saldo Rp 75.000

## 📝 Notes

- Schema menggunakan InnoDB engine untuk transaction support
- Auto-increment untuk ID
- Foreign keys dengan CASCADE delete
- Indexes untuk performance
- Timestamps untuk audit trail
