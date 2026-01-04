# ============================================
# BACKEND API SISTEM PARKIR
# Framework: Flask + MySQL
# File: app.py
# ============================================

from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS
import mysql.connector
from mysql.connector import Error
from datetime import datetime, timedelta
import logging
from functools import wraps

# ============================================
# FLASK APP CONFIGURATION
# ============================================
app = Flask(__name__)
CORS(app)

# Logging configuration
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ============================================
# KONFIGURASI DATABASE
# ============================================
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'parking_system',
    'port': 3306
}

# ============================================
# DATABASE FUNCTIONS
# ============================================
def get_db_connection():
    """Membuat koneksi ke database"""
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        if connection.is_connected():
            return connection
    except Error as e:
        logger.error(f"Error connecting to MySQL: {e}")
        return None

def execute_query(query, params=None, fetch_one=False, fetch_all=False):
    """Execute query dengan error handling"""
    connection = get_db_connection()
    if not connection:
        logger.error("Failed to connect to database")
        return None
    
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(query, params or ())
        
        if fetch_one:
            result = cursor.fetchone()
        elif fetch_all:
            result = cursor.fetchall()
        else:
            connection.commit()
            result = cursor.lastrowid or True
        
        cursor.close()
        connection.close()
        return result
    except Error as e:
        logger.error(f"Error executing query: {e}")
        logger.error(f"Query: {query}")
        logger.error(f"Params: {params}")
        if connection:
            connection.close()
        return None

# ============================================
# DECORATOR FOR ERROR HANDLING
# ============================================
def handle_errors(f):
    """Decorator untuk handle errors di semua endpoint"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            return f(*args, **kwargs)
        except Exception as e:
            logger.error(f"Error in {f.__name__}: {str(e)}")
            return jsonify({
                'status': 'error',
                'message': str(e)
            }), 500
    return decorated_function

# ============================================
# FUNGSI HELPER
# ============================================
def log_activity(log_type, card_uid, gate_id, message, ip_address):
    """Mencatat log aktivitas sistem"""
    query = """
        INSERT INTO system_logs (log_type, card_uid, gate_id, message, ip_address)
        VALUES (%s, %s, %s, %s, %s)
    """
    result = execute_query(query, (log_type, card_uid, gate_id, message, ip_address))
    if result:
        logger.info(f"[LOG] {log_type.upper()} - {message} - Card: {card_uid}")
    return result

def calculate_parking_cost_manual(entry_time, exit_time, vehicle_type):
    """Menghitung biaya parkir secara manual"""
    try:
        # Get parking rates
        query = """
            SELECT first_hour_rate, next_hour_rate, max_daily_rate 
            FROM parking_rates 
            WHERE vehicle_type = %s AND is_active = TRUE 
            LIMIT 1
        """
        rate = execute_query(query, (vehicle_type,), fetch_one=True)
        
        if not rate:
            logger.warning(f"No rate found for vehicle type: {vehicle_type}")
            return 0, 0
        
        # Calculate duration
        if isinstance(entry_time, str):
            entry_time = datetime.strptime(entry_time, '%Y-%m-%d %H:%M:%S')
        if isinstance(exit_time, str):
            exit_time = datetime.strptime(exit_time, '%Y-%m-%d %H:%M:%S')
        
        duration_delta = exit_time - entry_time
        duration_minutes = int(duration_delta.total_seconds() / 60)
        duration_hours = duration_minutes / 60.0
        
        # Calculate cost
        hours_ceiling = int(duration_hours) + (1 if duration_hours % 1 > 0 else 0)
        
        if hours_ceiling <= 1:
            cost = float(rate['first_hour_rate'])
        else:
            cost = float(rate['first_hour_rate']) + ((hours_ceiling - 1) * float(rate['next_hour_rate']))
        
        # Apply max daily rate
        if cost > float(rate['max_daily_rate']):
            cost = float(rate['max_daily_rate'])
        
        logger.info(f"Calculated cost: {cost} for duration: {duration_minutes} minutes")
        return duration_minutes, cost
        
    except Exception as e:
        logger.error(f"Error calculating parking cost: {e}")
        return 0, 0

def get_parking_capacity():
    """Mendapatkan informasi kapasitas parkir"""
    query = "SELECT * FROM parking_capacity WHERE id = 1"
    return execute_query(query, fetch_one=True)

def check_parking_availability():
    """Cek apakah masih ada slot parkir tersedia"""
    capacity = get_parking_capacity()
    if capacity:
        return capacity['available_slots'] > 0
    return False

# ============================================
# ROOT ENDPOINT
# ============================================
@app.route('/')
@handle_errors
def home():
    """Endpoint root dengan informasi API"""
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Parking System API</title>
        <style>
            body { 
                font-family: Arial; 
                max-width: 800px; 
                margin: 50px auto; 
                padding: 20px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
            }
            .container {
                background: white;
                color: #333;
                padding: 30px;
                border-radius: 15px;
                box-shadow: 0 10px 30px rgba(0,0,0,0.3);
            }
            h1 { color: #667eea; }
            .endpoint {
                background: #f8f9fa;
                padding: 15px;
                margin: 10px 0;
                border-radius: 8px;
                border-left: 4px solid #667eea;
            }
            .method {
                display: inline-block;
                padding: 5px 10px;
                border-radius: 5px;
                font-weight: bold;
                margin-right: 10px;
            }
            .get { background: #28a745; color: white; }
            .post { background: #007bff; color: white; }
            code { 
                background: #e9ecef; 
                padding: 2px 6px; 
                border-radius: 3px;
                font-family: monospace;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🚗 Parking System API Server</h1>
            <p><strong>Status:</strong> ✅ Running</p>
            <p><strong>Version:</strong> 1.0.0</p>
            <p><strong>Base URL:</strong> <code>http://localhost:5000/api</code></p>
            
            <h2>📡 Available Endpoints:</h2>
            
            <div class="endpoint">
                <span class="method post">POST</span>
                <code>/api/check_card</code>
                <p>Validasi kartu RFID untuk entry/exit</p>
            </div>
            
            <div class="endpoint">
                <span class="method post">POST</span>
                <code>/api/record_entry</code>
                <p>Mencatat kendaraan masuk parkir</p>
            </div>
            
            <div class="endpoint">
                <span class="method post">POST</span>
                <code>/api/record_exit</code>
                <p>Mencatat kendaraan keluar & hitung biaya</p>
            </div>
            
            <div class="endpoint">
                <span class="method get">GET</span>
                <code>/api/dashboard</code>
                <p>Data lengkap untuk dashboard monitoring</p>
            </div>
            
            <div class="endpoint">
                <span class="method get">GET</span>
                <code>/api/cards</code>
                <p>Daftar semua kartu RFID terdaftar</p>
            </div>
            
            <div class="endpoint">
                <span class="method post">POST</span>
                <code>/api/cards/add</code>
                <p>Menambah kartu RFID baru</p>
            </div>
            
            <div class="endpoint">
                <span class="method get">GET</span>
                <code>/api/statistics</code>
                <p>Statistik parkir dan pendapatan</p>
            </div>
            
            <div class="endpoint">
                <span class="method get">GET</span>
                <code>/api/test</code>
                <p>Test koneksi database</p>
            </div>
            
            <hr>
            <p style="text-align: center; color: #666;">
                Made with ❤️ for Parking System Project
            </p>
        </div>
    </body>
    </html>
    """
    return render_template_string(html)

# ============================================
# TEST ENDPOINT
# ============================================
# ============================================
# CARD VALIDATION ENDPOINTS
# ============================================
@app.route('/api/check_card', methods=['POST'])
@handle_errors
def check_card():
    """Mengecek validitas kartu RFID untuk entry atau exit"""
    data = request.get_json()
    
    if not data:
        return jsonify({'status': 'error', 'message': 'No data provided'}), 400
    
    card_uid = data.get('card_uid')
    action = data.get('action')
    gate_id = data.get('gate_id', 'UNKNOWN')
    
    if not card_uid:
        return jsonify({'status': 'error', 'message': 'Card UID is required'}), 400
    
    if action not in ['entry', 'exit']:
        return jsonify({'status': 'error', 'message': 'Action must be "entry" or "exit"'}), 400
    
    logger.info(f"[CHECK_CARD] Card: {card_uid}, Action: {action}, Gate: {gate_id}")
    
    # Cek apakah kartu terdaftar
    query = "SELECT * FROM parking_cards WHERE card_uid = %s"
    card = execute_query(query, (card_uid,), fetch_one=True)
    
    # ============================================
    # ENTRY LOGIC - AUTO REGISTER KARTU BARU
    # ============================================
    if action == 'entry':
        # Jika kartu TIDAK ADA → AUTO REGISTER!
        if not card:
            logger.info(f"[AUTO_REGISTER] New card detected: {card_uid}")
            
            # Daftarkan kartu baru otomatis
            query = """
                INSERT INTO parking_cards 
                (card_uid, owner_name, vehicle_number, vehicle_type, balance, is_active)
                VALUES (%s, %s, %s, %s, %s, TRUE)
            """
            new_card_id = execute_query(query, (
                card_uid,
                f"User-{card_uid[-4:]}",  # Nama default: User-6316
                f"B {card_uid[-4:]} XXX",  # Plat default: B 6316 XXX
                'Mobil',                    # Default: Mobil
                100000                      # Saldo awal: Rp 100.000
            ))
            
            if not new_card_id:
                return jsonify({'status': 'error', 'message': 'Failed to register new card'}), 500
            
            # Ambil data kartu yang baru didaftarkan
            query = "SELECT * FROM parking_cards WHERE card_uid = %s"
            card = execute_query(query, (card_uid,), fetch_one=True)
            
            log_activity('entry', card_uid, gate_id, f'New card auto-registered - {card["owner_name"]}', request.remote_addr)
            
            # Return dengan flag kartu baru
            return jsonify({
                'status': 'success',
                'message': 'New card registered successfully',
                'data': {
                    'owner_name': card['owner_name'],
                    'vehicle_number': card['vehicle_number'],
                    'vehicle_type': card['vehicle_type'],
                    'balance': float(card['balance']),
                    'is_new_card': True
                }
            })
        
        # Cek apakah kartu aktif
        if not card['is_active']:
            log_activity('error', card_uid, gate_id, 'Card is inactive', request.remote_addr)
            return jsonify({'status': 'error', 'message': 'Card is inactive'}), 403
        
        # Cek apakah sudah check-in
        query = "SELECT * FROM parking_sessions WHERE card_uid = %s AND status = 'checked_in'"
        active_session = execute_query(query, (card_uid,), fetch_one=True)
        
        if active_session:
            return jsonify({
                'status': 'error',
                'message': 'Card already checked in',
                'session_id': active_session['id']
            }), 400
        
        # Cek kapasitas parkir
        if not check_parking_availability():
            log_activity('error', card_uid, gate_id, 'Parking full', request.remote_addr)
            return jsonify({'status': 'error', 'message': 'Parking is full'}), 400
        
        log_activity('entry', card_uid, gate_id, f'Card validated for entry - {card["owner_name"]}', request.remote_addr)
        
        return jsonify({
            'status': 'success',
            'message': 'Card valid for entry',
            'data': {
                'owner_name': card['owner_name'],
                'vehicle_number': card['vehicle_number'],
                'vehicle_type': card['vehicle_type'],
                'balance': float(card['balance']),
                'is_new_card': False
            }
        })
    
    # ============================================
    # EXIT LOGIC - HITUNG BIAYA PARKIR
    # ============================================
    elif action == 'exit':
        # Untuk exit, kartu HARUS sudah terdaftar
        if not card:
            log_activity('error', card_uid, gate_id, 'Card not registered', request.remote_addr)
            return jsonify({'status': 'error', 'message': 'Card not registered. Please enter first.'}), 404
        
        if not card['is_active']:
            log_activity('error', card_uid, gate_id, 'Card is inactive', request.remote_addr)
            return jsonify({'status': 'error', 'message': 'Card is inactive'}), 403
        
        # Cek apakah ada session aktif
        query = """
            SELECT * FROM parking_sessions 
            WHERE card_uid = %s AND status = 'checked_in'
            ORDER BY entry_time DESC LIMIT 1
        """
        session = execute_query(query, (card_uid,), fetch_one=True)
        
        if not session:
            log_activity('error', card_uid, gate_id, 'No active session', request.remote_addr)
            return jsonify({'status': 'error', 'message': 'No active parking session found. Did you check in?'}), 404
        
        # Hitung biaya parkir
        entry_time = session['entry_time']
        exit_time = datetime.now()
        duration, cost = calculate_parking_cost_manual(entry_time, exit_time, card['vehicle_type'])
        
        log_activity('exit', card_uid, gate_id, f'Card validated for exit - Cost: Rp {cost:,.0f}', request.remote_addr)
        
        return jsonify({
            'status': 'success',
            'message': 'Card valid for exit',
            'data': {
                'owner_name': card['owner_name'],
                'vehicle_number': card['vehicle_number'],
                'vehicle_type': card['vehicle_type'],
                'entry_time': entry_time.strftime('%Y-%m-%d %H:%M:%S'),
                'exit_time': exit_time.strftime('%Y-%m-%d %H:%M:%S'),
                'duration': f"{duration} menit",
                'duration_minutes': duration,
                'cost': cost,
                'balance': float(card['balance']),
                'sufficient_balance': float(card['balance']) >= cost
            }
        })

# ============================================
# PARKING SESSION ENDPOINTS
# ============================================
@app.route('/api/record_entry', methods=['POST'])
@handle_errors
def record_entry():
    """Mencatat entry parkir"""
    data = request.get_json()
    
    if not data:
        return jsonify({'status': 'error', 'message': 'No data provided'}), 400
    
    card_uid = data.get('card_uid')
    gate_id = data.get('gate_id', 'ENTRANCE')
    
    if not card_uid:
        return jsonify({'status': 'error', 'message': 'Card UID is required'}), 400
    
    logger.info(f"[RECORD_ENTRY] Card: {card_uid}, Gate: {gate_id}")
    
    query = """
        INSERT INTO parking_sessions (card_uid, entry_time, entry_gate, status)
        VALUES (%s, NOW(), %s, 'checked_in')
    """
    session_id = execute_query(query, (card_uid, gate_id))
    
    if session_id:
        log_activity('entry', card_uid, gate_id, 'Vehicle entered parking', request.remote_addr)
        capacity = get_parking_capacity()
        
        return jsonify({
            'status': 'success',
            'message': 'Entry recorded successfully',
            'session_id': session_id,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'capacity': {
                'total': capacity['total_slots'] if capacity else 0,
                'occupied': capacity['occupied_slots'] if capacity else 0,
                'available': capacity['available_slots'] if capacity else 0
            }
        })
    else:
        return jsonify({'status': 'error', 'message': 'Failed to record entry'}), 500

@app.route('/api/record_exit', methods=['POST'])
@handle_errors
def record_exit():
    """Mencatat exit parkir dan proses pembayaran"""
    data = request.get_json()
    
    if not data:
        return jsonify({'status': 'error', 'message': 'No data provided'}), 400
    
    card_uid = data.get('card_uid')
    gate_id = data.get('gate_id', 'EXIT')
    payment_method = data.get('payment_method', 'RFID_Balance')
    
    if not card_uid:
        return jsonify({'status': 'error', 'message': 'Card UID is required'}), 400
    
    logger.info(f"[RECORD_EXIT] Card: {card_uid}, Gate: {gate_id}")
    
    query = """
        SELECT ps.*, pc.vehicle_type, pc.balance, pc.owner_name
        FROM parking_sessions ps
        JOIN parking_cards pc ON ps.card_uid = pc.card_uid
        WHERE ps.card_uid = %s AND ps.status = 'checked_in'
        ORDER BY ps.entry_time DESC LIMIT 1
    """
    session = execute_query(query, (card_uid,), fetch_one=True)
    
    if not session:
        return jsonify({'status': 'error', 'message': 'No active session found'}), 404
    
    exit_time = datetime.now()
    duration, cost = calculate_parking_cost_manual(session['entry_time'], exit_time, session['vehicle_type'])
    
    query = """
        UPDATE parking_sessions 
        SET exit_time = %s, duration_minutes = %s, parking_cost = %s, status = 'checked_out', exit_gate = %s
        WHERE id = %s
    """
    update_result = execute_query(query, (exit_time, duration, cost, gate_id, session['id']))
    
    if not update_result:
        return jsonify({'status': 'error', 'message': 'Failed to update session'}), 500
    
    query = """
        INSERT INTO transactions (session_id, card_uid, amount, payment_method, transaction_status)
        VALUES (%s, %s, %s, %s, 'completed')
    """
    transaction_id = execute_query(query, (session['id'], card_uid, cost, payment_method))
    
    remaining_balance = float(session['balance'])
    if payment_method == 'RFID_Balance' and remaining_balance >= cost:
        query = "UPDATE parking_cards SET balance = balance - %s WHERE card_uid = %s"
        execute_query(query, (cost, card_uid))
        remaining_balance -= cost
    
    log_activity('exit', card_uid, gate_id, f'Vehicle exited - Duration: {duration}min, Cost: Rp {cost:,.0f}', request.remote_addr)
    
    capacity = get_parking_capacity()
    
    return jsonify({
        'status': 'success',
        'message': 'Exit recorded successfully',
        'data': {
            'session_id': session['id'],
            'transaction_id': transaction_id,
            'owner_name': session['owner_name'],
            'entry_time': session['entry_time'].strftime('%Y-%m-%d %H:%M:%S'),
            'exit_time': exit_time.strftime('%Y-%m-%d %H:%M:%S'),
            'duration_minutes': duration,
            'duration_display': f"{duration // 60}h {duration % 60}m" if duration >= 60 else f"{duration}m",
            'cost': cost,
            'payment_method': payment_method,
            'previous_balance': float(session['balance']),
            'remaining_balance': remaining_balance,
            'capacity': {
                'total': capacity['total_slots'] if capacity else 0,
                'occupied': capacity['occupied_slots'] if capacity else 0,
                'available': capacity['available_slots'] if capacity else 0
            }
        }
    })

# ============================================
# DASHBOARD ENDPOINT
# ============================================
@app.route('/api/dashboard', methods=['GET'])
@handle_errors
def get_dashboard_data():
    """Mendapatkan data lengkap untuk dashboard"""
    logger.info("[DASHBOARD] Fetching dashboard data")
    
    capacity = get_parking_capacity()
    
    query = """
        SELECT 
            COUNT(*) as total_vehicles,
            COUNT(CASE WHEN status = 'checked_in' THEN 1 END) as currently_parked,
            COUNT(CASE WHEN status = 'checked_out' THEN 1 END) as completed,
            COALESCE(SUM(parking_cost), 0) as total_revenue
        FROM parking_sessions
        WHERE DATE(entry_time) = CURDATE()
    """
    daily_stats = execute_query(query, fetch_one=True)
    
    query = """
        SELECT 
            ps.id, ps.card_uid, pc.owner_name, pc.vehicle_number, pc.vehicle_type,
            ps.entry_time, TIMESTAMPDIFF(MINUTE, ps.entry_time, NOW()) as duration_minutes,
            ps.entry_gate, ps.status
        FROM parking_sessions ps
        JOIN parking_cards pc ON ps.card_uid = pc.card_uid
        WHERE ps.status = 'checked_in'
        ORDER BY ps.entry_time DESC
    """
    active_sessions = execute_query(query, fetch_all=True)
    
    query = "SELECT * FROM system_logs ORDER BY created_at DESC LIMIT 20"
    recent_logs = execute_query(query, fetch_all=True)
    
    return jsonify({
        'status': 'success',
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'data': {
            'capacity': capacity or {},
            'daily_stats': daily_stats or {},
            'active_sessions': active_sessions or [],
            'recent_logs': recent_logs or []
        }
    })

# ============================================
# CARDS MANAGEMENT ENDPOINTS
# ============================================
@app.route('/api/cards', methods=['GET'])
@handle_errors
def get_cards():
    """Mendapatkan semua kartu RFID terdaftar"""
    query = "SELECT * FROM parking_cards ORDER BY created_at DESC"
    cards = execute_query(query, fetch_all=True)
    
    return jsonify({
        'status': 'success',
        'count': len(cards) if cards else 0,
        'data': cards or []
    })

@app.route('/api/cards/add', methods=['POST'])
@handle_errors
def add_card():
    """Menambah kartu RFID baru"""
    data = request.get_json()
    
    if not data:
        return jsonify({'status': 'error', 'message': 'No data provided'}), 400
    
    required_fields = ['card_uid', 'owner_name', 'vehicle_number']
    for field in required_fields:
        if field not in data:
            return jsonify({'status': 'error', 'message': f'{field} is required'}), 400
    
    query = "SELECT * FROM parking_cards WHERE card_uid = %s"
    existing = execute_query(query, (data['card_uid'],), fetch_one=True)
    
    if existing:
        return jsonify({'status': 'error', 'message': 'Card UID already registered'}), 400
    
    query = """
        INSERT INTO parking_cards 
        (card_uid, owner_name, vehicle_number, vehicle_type, phone_number, balance)
        VALUES (%s, %s, %s, %s, %s, %s)
    """
    card_id = execute_query(query, (
        data.get('card_uid'),
        data.get('owner_name'),
        data.get('vehicle_number'),
        data.get('vehicle_type', 'Mobil'),
        data.get('phone_number', ''),
        data.get('balance', 0)
    ))
    
    if card_id:
        logger.info(f"[ADD_CARD] New card added: {data['card_uid']}")
        return jsonify({'status': 'success', 'message': 'Card added successfully', 'card_id': card_id})
    else:
        return jsonify({'status': 'error', 'message': 'Failed to add card'}), 500

@app.route('/api/cards/<card_uid>', methods=['GET'])
@handle_errors
def get_card_detail(card_uid):
    """Mendapatkan detail kartu RFID"""
    query = "SELECT * FROM parking_cards WHERE card_uid = %s"
    card = execute_query(query, (card_uid,), fetch_one=True)
    
    if not card:
        return jsonify({'status': 'error', 'message': 'Card not found'}), 404
    
    query = "SELECT * FROM parking_sessions WHERE card_uid = %s ORDER BY entry_time DESC LIMIT 10"
    history = execute_query(query, (card_uid,), fetch_all=True)
    
    return jsonify({
        'status': 'success',
        'data': {
            'card_info': card,
            'parking_history': history or []
        }
    })

@app.route('/api/cards/<card_uid>/topup', methods=['POST'])
@handle_errors
def topup_card(card_uid):
    """Top up saldo kartu"""
    data = request.get_json()
    
    if not data or 'amount' not in data:
        return jsonify({'status': 'error', 'message': 'Amount is required'}), 400
    
    amount = float(data['amount'])
    
    if amount <= 0:
        return jsonify({'status': 'error', 'message': 'Amount must be greater than 0'}), 400
    
    query = "UPDATE parking_cards SET balance = balance + %s WHERE card_uid = %s"
    result = execute_query(query, (amount, card_uid))
    
    if result:
        query = "SELECT balance FROM parking_cards WHERE card_uid = %s"
        card = execute_query(query, (card_uid,), fetch_one=True)
        
        logger.info(f"[TOPUP] Card {card_uid} topped up by Rp {amount:,.0f}")
        
        return jsonify({
            'status': 'success',
            'message': 'Top up successful',
            'data': {
                'amount': amount,
                'new_balance': float(card['balance']) if card else 0
            }
        })
    else:
        return jsonify({'status': 'error', 'message': 'Failed to top up'}), 500

# ============================================
# STATISTICS ENDPOINTS
# ============================================
@app.route('/api/statistics', methods=['GET'])
@handle_errors
def get_statistics():
    """Mendapatkan statistik parkir"""
    
    query = """
        SELECT 
            DATE_FORMAT(entry_time, '%Y-%m') as month,
            COUNT(*) as total_sessions,
            COALESCE(SUM(parking_cost), 0) as total_revenue,
            COALESCE(AVG(parking_cost), 0) as avg_cost_per_session,
            COALESCE(AVG(duration_minutes), 0) as avg_duration_minutes
        FROM parking_sessions
        WHERE status = 'checked_out'
        GROUP BY DATE_FORMAT(entry_time, '%Y-%m')
        ORDER BY month DESC
        LIMIT 12
    """
    monthly_revenue = execute_query(query, fetch_all=True)
    
    query = """
        SELECT 
            COUNT(*) as total_vehicles,
            COUNT(CASE WHEN status = 'checked_in' THEN 1 END) as currently_parked,
            COUNT(CASE WHEN status = 'checked_out' THEN 1 END) as completed,
            COALESCE(SUM(parking_cost), 0) as total_revenue
        FROM parking_sessions
        WHERE DATE(entry_time) = CURDATE()
    """
    today_stats = execute_query(query, fetch_one=True)
    
    query = """
        SELECT 
            COUNT(*) as total_vehicles,
            COALESCE(SUM(parking_cost), 0) as total_revenue,
            COALESCE(AVG(duration_minutes), 0) as avg_duration
        FROM parking_sessions
        WHERE YEARWEEK(entry_time, 1) = YEARWEEK(CURDATE(), 1)
        AND status = 'checked_out'
    """
    week_stats = execute_query(query, fetch_one=True)
    
    return jsonify({
        'status': 'success',
        'data': {
            'monthly_revenue': monthly_revenue or [],
            'today_stats': today_stats or {},
            'week_stats': week_stats or {}
        }
    })

# ============================================
# HEALTH CHECK
# ============================================
@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    try:
        connection = get_db_connection()
        db_status = 'connected' if connection else 'disconnected'
        if connection:
            connection.close()
        
        return jsonify({
            'status': 'healthy',
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'database': db_status,
            'version': '1.0.0'
        })
    except Exception as e:
        return jsonify({'status': 'unhealthy', 'error': str(e)}), 500

# ============================================
# ERROR HANDLERS
# ============================================
@app.errorhandler(404)
def not_found(error):
    return jsonify({'status': 'error', 'message': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'status': 'error', 'message': 'Internal server error'}), 500

@app.errorhandler(405)
def method_not_allowed(error):
    return jsonify({'status': 'error', 'message': 'Method not allowed'}), 405

# ============================================
# RUN SERVER
# ============================================
if __name__ == '__main__':
    print("\n" + "=" * 60)
    print("🚗 PARKING SYSTEM API SERVER")
    print("=" * 60)
    print(f"📡 Server URL     : http://0.0.0.0:5000")
    print(f"📊 Dashboard      : http://localhost:5000")
    print(f"🔧 API Endpoints  : http://localhost:5000/api/*")
    print(f"💾 Database       : {DB_CONFIG['database']}@{DB_CONFIG['host']}")
    print(f"🏥 Health Check   : http://localhost:5000/health")
    print("=" * 60)
    print("✅ Server is starting...")
    print("=" * 60 + "\n")
    
    connection = get_db_connection()
    if connection:
        print("✅ Database connection successful!\n")
        connection.close()
    else:
        print("❌ Database connection failed! Please check your configuration.\n")
    
    app.run(host='0.0.0.0', port=5000, debug=True, use_reloader=True)