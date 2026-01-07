-- ============================================
-- PARKING SYSTEM DATABASE SCHEMA
-- Database: parking_system
-- ============================================

-- Create database
CREATE DATABASE IF NOT EXISTS parking_system;
USE parking_system;

-- ============================================
-- TABLE: parking_cards
-- Menyimpan data kartu RFID yang terdaftar
-- ============================================
CREATE TABLE IF NOT EXISTS parking_cards (
    id INT AUTO_INCREMENT PRIMARY KEY,
    card_uid VARCHAR(50) UNIQUE NOT NULL,
    owner_name VARCHAR(100) NOT NULL,
    vehicle_number VARCHAR(20),
    vehicle_type ENUM('Mobil', 'Motor', 'Truck') DEFAULT 'Mobil',
    phone_number VARCHAR(20),
    balance DECIMAL(10,2) DEFAULT 0.00,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_card_uid (card_uid),
    INDEX idx_owner (owner_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================
-- TABLE: parking_rates
-- Tarif parkir berdasarkan jenis kendaraan
-- ============================================
CREATE TABLE IF NOT EXISTS parking_rates (
    id INT AUTO_INCREMENT PRIMARY KEY,
    vehicle_type ENUM('Mobil', 'Motor', 'Truck') NOT NULL,
    first_hour_rate DECIMAL(10,2) NOT NULL,
    next_hour_rate DECIMAL(10,2) NOT NULL,
    max_daily_rate DECIMAL(10,2) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_vehicle_type (vehicle_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================
-- TABLE: parking_sessions
-- Sesi parkir (entry & exit)
-- ============================================
CREATE TABLE IF NOT EXISTS parking_sessions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    card_uid VARCHAR(50) NOT NULL,
    entry_time TIMESTAMP NOT NULL,
    exit_time TIMESTAMP NULL,
    entry_gate VARCHAR(50) DEFAULT 'ENTRANCE',
    exit_gate VARCHAR(50) NULL,
    duration_minutes INT DEFAULT 0,
    parking_cost DECIMAL(10,2) DEFAULT 0.00,
    status ENUM('checked_in', 'checked_out', 'cancelled') DEFAULT 'checked_in',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (card_uid) REFERENCES parking_cards(card_uid) ON DELETE CASCADE,
    INDEX idx_card_uid (card_uid),
    INDEX idx_status (status),
    INDEX idx_entry_time (entry_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================
-- TABLE: transactions
-- Transaksi pembayaran parkir
-- ============================================
CREATE TABLE IF NOT EXISTS transactions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    session_id INT NOT NULL,
    card_uid VARCHAR(50) NOT NULL,
    amount DECIMAL(10,2) NOT NULL,
    payment_method ENUM('RFID_Balance', 'Cash', 'Transfer', 'E-Wallet') DEFAULT 'RFID_Balance',
    transaction_status ENUM('pending', 'completed', 'failed', 'refunded') DEFAULT 'completed',
    transaction_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (session_id) REFERENCES parking_sessions(id) ON DELETE CASCADE,
    FOREIGN KEY (card_uid) REFERENCES parking_cards(card_uid) ON DELETE CASCADE,
    INDEX idx_session (session_id),
    INDEX idx_card_uid (card_uid),
    INDEX idx_transaction_time (transaction_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================
-- TABLE: parking_capacity
-- Kapasitas parkir (total & tersedia)
-- ============================================
CREATE TABLE IF NOT EXISTS parking_capacity (
    id INT PRIMARY KEY DEFAULT 1,
    total_slots INT NOT NULL DEFAULT 100,
    occupied_slots INT DEFAULT 0,
    available_slots INT GENERATED ALWAYS AS (total_slots - occupied_slots) STORED,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================
-- TABLE: system_logs
-- Log aktivitas sistem
-- ============================================
CREATE TABLE IF NOT EXISTS system_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    log_type ENUM('entry', 'exit', 'error', 'info', 'warning') NOT NULL,
    card_uid VARCHAR(50),
    gate_id VARCHAR(50),
    message TEXT,
    ip_address VARCHAR(45),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_log_type (log_type),
    INDEX idx_card_uid (card_uid),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================
-- TRIGGERS
-- ============================================

-- Trigger: Update occupied_slots saat entry
DELIMITER $$
CREATE TRIGGER after_parking_entry
AFTER INSERT ON parking_sessions
FOR EACH ROW
BEGIN
    IF NEW.status = 'checked_in' THEN
        UPDATE parking_capacity SET occupied_slots = occupied_slots + 1 WHERE id = 1;
    END IF;
END$$
DELIMITER ;

-- Trigger: Update occupied_slots saat exit
DELIMITER $$
CREATE TRIGGER after_parking_exit
AFTER UPDATE ON parking_sessions
FOR EACH ROW
BEGIN
    IF OLD.status = 'checked_in' AND NEW.status = 'checked_out' THEN
        UPDATE parking_capacity SET occupied_slots = occupied_slots - 1 WHERE id = 1;
    END IF;
END$$
DELIMITER ;

-- ============================================
-- DEFAULT DATA
-- ============================================

-- Insert default parking capacity
INSERT INTO parking_capacity (id, total_slots, occupied_slots) 
VALUES (1, 100, 0)
ON DUPLICATE KEY UPDATE total_slots = 100;

-- Insert default parking rates
INSERT INTO parking_rates (vehicle_type, first_hour_rate, next_hour_rate, max_daily_rate, is_active)
VALUES 
    ('Mobil', 5000.00, 3000.00, 50000.00, TRUE),
    ('Motor', 2000.00, 1000.00, 20000.00, TRUE),
    ('Truck', 10000.00, 5000.00, 100000.00, TRUE)
ON DUPLICATE KEY UPDATE 
    first_hour_rate = VALUES(first_hour_rate),
    next_hour_rate = VALUES(next_hour_rate),
    max_daily_rate = VALUES(max_daily_rate);

-- ============================================
-- SAMPLE DATA (Optional - for testing)
-- ============================================

-- Sample cards
INSERT INTO parking_cards (card_uid, owner_name, vehicle_number, vehicle_type, phone_number, balance, is_active)
VALUES 
    ('ABC123456789', 'John Doe', 'B 1234 ABC', 'Mobil', '081234567890', 100000.00, TRUE),
    ('DEF987654321', 'Jane Smith', 'B 5678 DEF', 'Motor', '081298765432', 50000.00, TRUE),
    ('GHI111222333', 'Bob Johnson', 'B 9012 GHI', 'Mobil', '081211122233', 75000.00, TRUE)
ON DUPLICATE KEY UPDATE 
    owner_name = VALUES(owner_name),
    vehicle_number = VALUES(vehicle_number);

-- ============================================
-- VIEWS (untuk reporting)
-- ============================================

-- View: Active parking sessions
CREATE OR REPLACE VIEW v_active_sessions AS
SELECT 
    ps.id,
    ps.card_uid,
    pc.owner_name,
    pc.vehicle_number,
    pc.vehicle_type,
    ps.entry_time,
    ps.entry_gate,
    TIMESTAMPDIFF(MINUTE, ps.entry_time, NOW()) as duration_minutes,
    ps.status
FROM parking_sessions ps
JOIN parking_cards pc ON ps.card_uid = pc.card_uid
WHERE ps.status = 'checked_in'
ORDER BY ps.entry_time DESC;

-- View: Daily revenue
CREATE OR REPLACE VIEW v_daily_revenue AS
SELECT 
    DATE(ps.entry_time) as date,
    COUNT(*) as total_vehicles,
    SUM(ps.parking_cost) as total_revenue,
    AVG(ps.parking_cost) as avg_cost,
    AVG(ps.duration_minutes) as avg_duration
FROM parking_sessions ps
WHERE ps.status = 'checked_out'
GROUP BY DATE(ps.entry_time)
ORDER BY date DESC;

-- View: Card balance summary
CREATE OR REPLACE VIEW v_card_summary AS
SELECT 
    pc.card_uid,
    pc.owner_name,
    pc.vehicle_number,
    pc.vehicle_type,
    pc.balance,
    COUNT(ps.id) as total_visits,
    SUM(CASE WHEN ps.status = 'checked_in' THEN 1 ELSE 0 END) as currently_parked,
    MAX(ps.entry_time) as last_visit
FROM parking_cards pc
LEFT JOIN parking_sessions ps ON pc.card_uid = ps.card_uid
WHERE pc.is_active = TRUE
GROUP BY pc.card_uid, pc.owner_name, pc.vehicle_number, pc.vehicle_type, pc.balance;

-- ============================================
-- INDEXES untuk Performance
-- ============================================

-- Additional indexes for optimization
ALTER TABLE parking_sessions ADD INDEX idx_entry_exit (entry_time, exit_time);
ALTER TABLE transactions ADD INDEX idx_amount (amount);
ALTER TABLE system_logs ADD INDEX idx_type_date (log_type, created_at);

-- ============================================
-- STORED PROCEDURES (Optional)
-- ============================================

-- Procedure: Get parking statistics
DELIMITER $$
CREATE PROCEDURE sp_get_statistics(IN date_from DATE, IN date_to DATE)
BEGIN
    SELECT 
        DATE(entry_time) as date,
        COUNT(*) as total_vehicles,
        SUM(parking_cost) as revenue,
        AVG(duration_minutes) as avg_duration,
        MIN(duration_minutes) as min_duration,
        MAX(duration_minutes) as max_duration
    FROM parking_sessions
    WHERE DATE(entry_time) BETWEEN date_from AND date_to
    AND status = 'checked_out'
    GROUP BY DATE(entry_time)
    ORDER BY date;
END$$
DELIMITER ;

-- Procedure: Top up card balance
DELIMITER $$
CREATE PROCEDURE sp_topup_card(IN p_card_uid VARCHAR(50), IN p_amount DECIMAL(10,2))
BEGIN
    UPDATE parking_cards 
    SET balance = balance + p_amount 
    WHERE card_uid = p_card_uid;
    
    SELECT card_uid, owner_name, balance 
    FROM parking_cards 
    WHERE card_uid = p_card_uid;
END$$
DELIMITER ;

-- ============================================
-- GRANT PERMISSIONS (jika perlu user khusus)
-- ============================================

-- CREATE USER 'parking_user'@'localhost' IDENTIFIED BY 'parking_password';
-- GRANT ALL PRIVILEGES ON parking_system.* TO 'parking_user'@'localhost';
-- FLUSH PRIVILEGES;

-- ============================================
-- FINISHED
-- ============================================

SELECT 'Database schema created successfully!' as status;
