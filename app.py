# ============================================
# BACKEND API SISTEM PARKIR - MODULAR VERSION
# Framework: Flask + MySQL
# File: app.py
# ============================================

from flask import Flask, render_template, jsonify
from flask_cors import CORS
import logging
from functools import wraps

# Import configurations
from config.database import DB_CONFIG, SERVER_CONFIG, PARKING_SETTINGS

# Import models
from models.database import execute_query, get_parking_capacity, check_parking_availability

# Import utilities
from utils.helpers import log_activity, calculate_parking_cost_manual

# Import route blueprints
from routes.card_routes import init_cards_routes
from routes.parking_routes import init_parking_routes
from routes.dashboard_routes import init_dashboard_routes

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
# WRAPPER FUNCTIONS FOR DEPENDENCIES
# ============================================
def execute_query_wrapper(query, params=None, fetch_one=False, fetch_all=False):
    """Wrapper untuk execute_query dengan DB_CONFIG"""
    return execute_query(DB_CONFIG, query, params, fetch_one, fetch_all)

def get_parking_capacity_wrapper():
    """Wrapper untuk get_parking_capacity"""
    return get_parking_capacity(DB_CONFIG)

def check_parking_availability_wrapper():
    """Wrapper untuk check_parking_availability"""
    return check_parking_availability(DB_CONFIG)

def log_activity_wrapper(log_type, card_uid, gate_id, message, ip_address):
    """Wrapper untuk log_activity"""
    return log_activity(execute_query_wrapper, log_type, card_uid, gate_id, message, ip_address)

def calculate_parking_cost_wrapper(entry_time, exit_time, vehicle_type):
    """Wrapper untuk calculate_parking_cost_manual"""
    return calculate_parking_cost_manual(execute_query_wrapper, entry_time, exit_time, vehicle_type)

# ============================================
# REGISTER BLUEPRINTS
# ============================================

# Initialize cards routes
cards_bp = init_cards_routes(execute_query_wrapper, log_activity_wrapper)
app.register_blueprint(cards_bp, url_prefix='/api')

# Initialize parking routes
parking_bp = init_parking_routes(
    execute_query_wrapper,
    log_activity_wrapper,
    calculate_parking_cost_wrapper,
    check_parking_availability_wrapper,
    get_parking_capacity_wrapper,
    PARKING_SETTINGS['default_balance']
)
app.register_blueprint(parking_bp, url_prefix='/api')

# Initialize dashboard routes
dashboard_bp = init_dashboard_routes(execute_query_wrapper, get_parking_capacity_wrapper)
app.register_blueprint(dashboard_bp, url_prefix='/api')

# ============================================
# ROOT & WEB ENDPOINTS
# ============================================

@app.route('/')
@handle_errors
def home():
    """Endpoint root dengan informasi API"""
    return render_template('index.html')

@app.route('/dashboard')
@handle_errors
def dashboard():
    """Dashboard monitoring page"""
    return render_template('dashboard.html')

# ============================================
# HEALTH CHECK
# ============================================

@app.route('/health', methods=['GET'])
@handle_errors
def health_check():
    """Health check endpoint"""
    from models.database import get_db_connection
    from datetime import datetime
    
    connection = get_db_connection(DB_CONFIG)
    db_status = 'connected' if connection else 'disconnected'
    if connection:
        connection.close()
    
    return jsonify({
        'status': 'healthy' if db_status == 'connected' else 'degraded',
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'database': db_status,
        'version': '2.0.0'
    })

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
    print("🚗 PARKING SYSTEM API SERVER - MODULAR VERSION")
    print("=" * 60)
    print(f"📡 Server URL     : http://{SERVER_CONFIG['host']}:{SERVER_CONFIG['port']}")
    print(f"📊 Dashboard      : http://localhost:{SERVER_CONFIG['port']}/dashboard")
    print(f"🔧 API Endpoints  : http://localhost:{SERVER_CONFIG['port']}/api/*")
    print(f"💾 Database       : {DB_CONFIG['database']}@{DB_CONFIG['host']}")
    print(f"🏥 Health Check   : http://localhost:{SERVER_CONFIG['port']}/health")
    print("=" * 60)
    print("✅ Server is starting...")
    print("=" * 60 + "\n")
    
    # Test database connection
    from models.database import get_db_connection
    connection = get_db_connection(DB_CONFIG)
    if connection:
        print("✅ Database connection successful!\n")
        connection.close()
    else:
        print("❌ Database connection failed! Please check your configuration.\n")
    
    app.run(
        host=SERVER_CONFIG['host'],
        port=SERVER_CONFIG['port'],
        debug=SERVER_CONFIG['debug'],
        use_reloader=True
    )
