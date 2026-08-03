import sqlite3
import firebase_admin
from firebase_admin import credentials, db
import json
import os
from database import DB_FILE, get_connection, init_db

CONFIG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "firebase_config.json")

def save_firebase_config(cred_path, db_url):
    """
    Saves firebase configuration details locally.
    """
    config = {
        "cred_path": cred_path,
        "db_url": db_url
    }
    with open(CONFIG_FILE, "w") as f:
        json.dump(config, f, indent=4)

def load_firebase_config():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r") as f:
                return json.load(f)
        except Exception:
            return None
    return None

def test_firebase_connection():
    config = load_firebase_config()
    if not config:
        return False, "No Firebase configuration found."
        
    cred_path = config.get("cred_path")
    db_url = config.get("db_url")
    
    if not cred_path or not os.path.exists(cred_path):
        return False, "Credentials JSON file not found."
    if not db_url:
        return False, "Database URL is empty."
        
    try:
        # Initialize Firebase if not already initialized
        if not firebase_admin._apps:
            cred = credentials.Certificate(cred_path)
            firebase_admin.initialize_app(cred, {
                'databaseURL': db_url
            })
            
        # Try writing a connection test
        ref = db.reference('/connection_test')
        ref.set({"status": "connected", "timestamp": {".sv": "timestamp"}})
        return True, "Firebase connected successfully!"
    except Exception as e:
        return False, f"Connection failed: {str(e)}"

def backup_to_firebase():
    """
    Dumps all tables from SQLite database to Firebase under a backup path.
    """
    config = load_firebase_config()
    if not config:
        return False, "Firebase is not configured."
        
    connected, err = test_firebase_connection()
    if not connected:
        return False, f"Firebase sync failed: {err}"
        
    try:
        backup_data = {}
        with get_connection() as conn:
            cursor = conn.cursor()
            
            # Fetch all table names
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [r[0] for r in cursor.fetchall() if not r[0].startswith("sqlite_")]
            
            for table in tables:
                cursor.execute(f"SELECT * FROM {table}")
                rows = cursor.fetchall()
                # Convert rows to list of dicts
                rows_dict = [dict(r) for r in rows]
                backup_data[table] = rows_dict
                
        # Set database reference under /tejas_masale_backup
        ref = db.reference('/tejas_masale_backup')
        ref.set(backup_data)
        return True, "Database successfully backed up to Firebase!"
    except Exception as e:
        return False, f"Sync error: {str(e)}"

def restore_from_firebase():
    """
    Downloads backup from Firebase and overwrites the local database.
    """
    config = load_firebase_config()
    if not config:
        return False, "Firebase is not configured."
        
    connected, err = test_firebase_connection()
    if not connected:
        return False, f"Firebase connection failed: {err}"
        
    try:
        ref = db.reference('/tejas_masale_backup')
        backup_data = ref.get()
        
        if not backup_data:
            return False, "No backup data found on Firebase."
            
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("PRAGMA foreign_keys = OFF;")
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [r[0] for r in cursor.fetchall() if not r[0].startswith("sqlite_")]
            for table in tables:
                cursor.execute(f"DELETE FROM {table};")
            cursor.execute("PRAGMA foreign_keys = ON;")
            conn.commit()
            
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("PRAGMA foreign_keys = OFF;")
            
            for table_name, rows in backup_data.items():
                if not rows:
                    continue
                # Get columns from the first row dict
                cols = list(rows[0].keys())
                placeholders = ", ".join(["?"] * len(cols))
                col_names = ", ".join(cols)
                
                query = f"INSERT OR REPLACE INTO {table_name} ({col_names}) VALUES ({placeholders})"
                
                insert_data = []
                for row in rows:
                    insert_data.append(tuple(row.get(col) for col in cols))
                    
                cursor.executemany(query, insert_data)
                
            cursor.execute("PRAGMA foreign_keys = ON;")
            conn.commit()
            
        return True, "Database successfully restored from Firebase!"
    except Exception as e:
        return False, f"Restore error: {str(e)}"
