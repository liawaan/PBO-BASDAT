# ============================================
# PARKING SESSION ROUTES
# ============================================

from flask import Blueprint, request, jsonify
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

parking_bp = Blueprint('parking', __name__)

def init_parking_routes(execute_query, log_activity, calculate_parking_cost, check_parking_availability, get_parking_capacity, default_balance):
    """Initialize parking routes with dependencies"""
    
    @parking_bp.route('/check_card', methods=['POST'])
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
                    f"User-{card_uid[-4:]}",
                    f"B {card_uid[-4:]} XXX",
                    'Mobil',
                    default_balance
                ))
                
                if not new_card_id:
                    return jsonify({'status': 'error', 'message': 'Failed to register new card'}), 500
                
                # Ambil data kartu yang baru didaftarkan
                query = "SELECT * FROM parking_cards WHERE card_uid = %s"
                card = execute_query(query, (card_uid,), fetch_one=True)
                
                log_activity('entry', card_uid, gate_id, f'New card auto-registered - {card["owner_name"]}', request.remote_addr)
                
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
            duration, cost = calculate_parking_cost(entry_time, exit_time, card['vehicle_type'])
            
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

    @parking_bp.route('/record_entry', methods=['POST'])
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

    @parking_bp.route('/record_exit', methods=['POST'])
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
        duration, cost = calculate_parking_cost(session['entry_time'], exit_time, session['vehicle_type'])
        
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
    
    return parking_bp
