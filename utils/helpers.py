# ============================================
# HELPER FUNCTIONS & UTILITIES
# ============================================

from datetime import datetime
import logging

logger = logging.getLogger(__name__)

# ============================================
# LOGGING FUNCTIONS
# ============================================

def log_activity(execute_query, log_type, card_uid, gate_id, message, ip_address):
    """Mencatat log aktivitas sistem"""
    query = """
        INSERT INTO system_logs (log_type, card_uid, gate_id, message, ip_address)
        VALUES (%s, %s, %s, %s, %s)
    """
    result = execute_query(query, (log_type, card_uid, gate_id, message, ip_address))
    if result:
        logger.info(f"[LOG] {log_type.upper()} - {message} - Card: {card_uid}")
    return result

# ============================================
# PARKING COST CALCULATION
# ============================================

def calculate_parking_cost_manual(execute_query, entry_time, exit_time, vehicle_type):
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
