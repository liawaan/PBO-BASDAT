# ============================================
# DASHBOARD & STATISTICS ROUTES
# ============================================

from flask import Blueprint, request, jsonify
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

dashboard_bp = Blueprint('dashboard', __name__)

def init_dashboard_routes(execute_query, get_parking_capacity):
    """Initialize dashboard routes with dependencies"""
    
    @dashboard_bp.route('/dashboard', methods=['GET'])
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

    @dashboard_bp.route('/statistics', methods=['GET'])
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
    
    return dashboard_bp
