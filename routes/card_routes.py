# ============================================
# CARD MANAGEMENT ROUTES
# ============================================

from flask import Blueprint, request, jsonify
import logging

logger = logging.getLogger(__name__)

cards_bp = Blueprint('cards', __name__)

def init_cards_routes(execute_query, log_activity):
    """Initialize card routes with dependencies"""
    
    @cards_bp.route('/cards', methods=['GET'])
    def get_cards():
        """Mendapatkan semua kartu RFID terdaftar"""
        query = "SELECT * FROM parking_cards ORDER BY created_at DESC"
        cards = execute_query(query, fetch_all=True)
        
        return jsonify({
            'status': 'success',
            'count': len(cards) if cards else 0,
            'data': cards or []
        })

    @cards_bp.route('/cards/add', methods=['POST'])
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

    @cards_bp.route('/cards/<card_uid>', methods=['GET'])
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

    @cards_bp.route('/cards/<card_uid>/topup', methods=['POST'])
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
    
    return cards_bp
