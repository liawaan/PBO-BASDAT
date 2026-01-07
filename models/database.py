# ============================================
# DATABASE MODELS & HELPER FUNCTIONS
# ============================================

import mysql.connector
from mysql.connector import Error
import logging

logger = logging.getLogger(__name__)

# ============================================
# DATABASE CONNECTION
# ============================================

def get_db_connection(db_config):
    """Membuat koneksi ke database"""
    try:
        connection = mysql.connector.connect(**db_config)
        if connection.is_connected():
            return connection
    except Error as e:
        logger.error(f"Error connecting to MySQL: {e}")
        return None

def execute_query(db_config, query, params=None, fetch_one=False, fetch_all=False):
    """Execute query dengan error handling"""
    connection = get_db_connection(db_config)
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
# PARKING CAPACITY FUNCTIONS
# ============================================

def get_parking_capacity(db_config):
    """Mendapatkan informasi kapasitas parkir"""
    query = "SELECT * FROM parking_capacity WHERE id = 1"
    return execute_query(db_config, query, fetch_one=True)

def check_parking_availability(db_config):
    """Cek apakah masih ada slot parkir tersedia"""
    capacity = get_parking_capacity(db_config)
    if capacity:
        return capacity['available_slots'] > 0
    return False
