import sqlite3
import os
import uuid
from datetime import datetime

DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tejas_masale.db")

def get_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("PRAGMA foreign_keys = ON;")
    
    # Locations Table (godowns, shops, cold storage)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS locations (
        id TEXT PRIMARY KEY,
        type TEXT NOT NULL,          -- 'godown', 'shop', 'cold storage'
        name TEXT UNIQUE NOT NULL,
        address TEXT
    )""")
    
    # Unified Inventory table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS inventory (
        name TEXT NOT NULL,
        purchase_price REAL DEFAULT 0.0,
        mrp REAL DEFAULT 0.0,
        quantity INTEGER DEFAULT 0,
        type TEXT NOT NULL,          -- 'godown', 'shop', 'cold storage'
        type_name TEXT NOT NULL,     -- Name from locations
        PRIMARY KEY (name, type, type_name)
    )""")
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS workers (
        id TEXT PRIMARY KEY,
        name TEXT UNIQUE NOT NULL,
        phone TEXT,
        salary_rate REAL DEFAULT 0.0,
        salary_balance REAL DEFAULT 0.0
    )""")
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS worker_transactions (
        id TEXT PRIMARY KEY,
        worker_id TEXT,
        type TEXT NOT NULL,
        amount REAL NOT NULL,
        date TEXT NOT NULL,
        notes TEXT,
        FOREIGN KEY(worker_id) REFERENCES workers(id) ON DELETE CASCADE
    )""")
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS customers (
        id TEXT PRIMARY KEY,
        name TEXT UNIQUE NOT NULL,
        phone TEXT,
        credit_balance REAL DEFAULT 0.0
    )""")
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS customer_transactions (
        id TEXT PRIMARY KEY,
        customer_id TEXT,
        type TEXT NOT NULL,
        amount REAL NOT NULL,
        date TEXT NOT NULL,
        notes TEXT,
        FOREIGN KEY(customer_id) REFERENCES customers(id) ON DELETE CASCADE
    )""")
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS stock_transfers (
        id TEXT PRIMARY KEY,
        source_type TEXT NOT NULL,
        source_name TEXT NOT NULL,
        target_type TEXT NOT NULL,
        target_name TEXT NOT NULL,
        product_name TEXT NOT NULL,
        quantity INTEGER NOT NULL,
        date TEXT NOT NULL,
        notes TEXT
    )""")

    conn.commit()
    conn.close()

# Locations CRUD
def get_locations():
    with get_connection() as conn:
        return conn.execute("SELECT * FROM locations ORDER BY type, name").fetchall()

def add_location(item_type, name, address=""):
    with get_connection() as conn:
        try:
            lid = uuid.uuid4().hex
            conn.execute("INSERT INTO locations (id, type, name, address) VALUES (?, ?, ?, ?)", 
                         (lid, item_type, name, address))
            conn.commit()
            return lid
        except sqlite3.IntegrityError:
            return None

def update_location(loc_id, item_type, name, address=""):
    with get_connection() as conn:
        try:
            conn.execute("UPDATE locations SET type = ?, name = ?, address = ? WHERE id = ?", 
                         (item_type, name, address, loc_id))
            conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False

def delete_location(loc_id):
    with get_connection() as conn:
        conn.execute("DELETE FROM locations WHERE id = ?", (loc_id,))
        conn.commit()

# Inventory CRUD
def get_inventory():
    with get_connection() as conn:
        return conn.execute("SELECT * FROM inventory ORDER BY type, type_name, name").fetchall()

def update_inventory(name, purchase_price, mrp, quantity, item_type, type_name):
    with get_connection() as conn:
        exists = conn.execute("""
            SELECT 1 FROM inventory 
            WHERE name = ? AND type = ? AND type_name = ?
        """, (name, item_type, type_name)).fetchone()
        
        if exists:
            conn.execute("""
                UPDATE inventory SET purchase_price = ?, mrp = ?, quantity = ?
                WHERE name = ? AND type = ? AND type_name = ?
            """, (purchase_price, mrp, quantity, name, item_type, type_name))
        else:
            conn.execute("""
                INSERT INTO inventory (name, purchase_price, mrp, quantity, type, type_name)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (name, purchase_price, mrp, quantity, item_type, type_name))
        conn.commit()

def delete_inventory_item(name, item_type, type_name):
    with get_connection() as conn:
        conn.execute("""
            DELETE FROM inventory 
            WHERE name = ? AND type = ? AND type_name = ?
        """, (name, item_type, type_name))
        conn.commit()

# Helper queries
def get_location_names(item_type):
    with get_connection() as conn:
        rows = conn.execute("SELECT name FROM locations WHERE type = ? ORDER BY name", (item_type,)).fetchall()
        return [r['name'] for r in rows]

def get_product_names():
    with get_connection() as conn:
        rows = conn.execute("SELECT DISTINCT name FROM inventory").fetchall()
        return [r['name'] for r in rows]

# Transfer logic (supports godown, shop, cold storage)
def transfer_stock(source_type, source_name, target_type, target_name, product_name, quantity, operator="System"):
    if quantity <= 0:
        return False, "Quantity must be greater than zero."
        
    with get_connection() as conn:
        cursor = conn.cursor()
        
        # 1. Check source stock
        src_stock = cursor.execute("""
            SELECT quantity, purchase_price, mrp FROM inventory 
            WHERE name = ? AND type = ? AND type_name = ?
        """, (product_name, source_type, source_name)).fetchone()
        
        if not src_stock or src_stock['quantity'] < quantity:
            avail = src_stock['quantity'] if src_stock else 0
            return False, f"Insufficient stock in source. Available: {avail}"
            
        purchase_price = src_stock['purchase_price']
        mrp = src_stock['mrp']
        
        # 2. Subtract from source
        cursor.execute("""
            UPDATE inventory SET quantity = quantity - ? 
            WHERE name = ? AND type = ? AND type_name = ?
        """, (quantity, product_name, source_type, source_name))
        
        # 3. Add to target
        tgt_stock = cursor.execute("""
            SELECT 1 FROM inventory 
            WHERE name = ? AND type = ? AND type_name = ?
        """, (product_name, target_type, target_name)).fetchone()
        
        if tgt_stock:
            cursor.execute("""
                UPDATE inventory SET quantity = quantity + ? 
                WHERE name = ? AND type = ? AND type_name = ?
            """, (quantity, product_name, target_type, target_name))
        else:
            cursor.execute("""
                INSERT INTO inventory (name, purchase_price, mrp, quantity, type, type_name)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (product_name, purchase_price, mrp, quantity, target_type, target_name))
            
        # 4. Log transfer
        cursor.execute("""
            INSERT INTO stock_transfers (id, source_type, source_name, target_type, target_name, product_name, quantity, date, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (uuid.uuid4().hex, source_type, source_name, target_type, target_name, product_name, quantity,
              datetime.now().strftime("%Y-%m-%d %H:%M:%S"), f"Transferred by {operator}"))
              
        conn.commit()
        return True, "Transfer completed successfully."

# Sales logic (Shop/Cold Storage to Customer)
def record_sale(source_type, source_name, customer_id, product_name, quantity, sell_price, is_credit=True, notes=""):
    if quantity <= 0:
        return False, "Quantity must be greater than zero."
        
    with get_connection() as conn:
        cursor = conn.cursor()
        
        # Check source stock
        stock = cursor.execute("""
            SELECT quantity, purchase_price FROM inventory 
            WHERE name = ? AND type = ? AND type_name = ?
        """, (product_name, source_type, source_name)).fetchone()
        
        if not stock or stock['quantity'] < quantity:
            avail = stock['quantity'] if stock else 0
            return False, f"Insufficient stock. Available: {avail}"
            
        # Subtract stock
        cursor.execute("""
            UPDATE inventory SET quantity = quantity - ? 
            WHERE name = ? AND type = ? AND type_name = ?
        """, (quantity, product_name, source_type, source_name))
        
        total_amount = sell_price * quantity
        
        # Log sale
        customer_name = "Walk-in"
        if customer_id:
            cust = cursor.execute("SELECT name FROM customers WHERE id = ?", (customer_id,)).fetchone()
            if cust:
                customer_name = cust['name']
                
        cursor.execute("""
            INSERT INTO stock_transfers (id, source_type, source_name, target_type, target_name, product_name, quantity, date, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (uuid.uuid4().hex, source_type, source_name, "customer", customer_name, product_name, quantity,
              datetime.now().strftime("%Y-%m-%d %H:%M:%S"), f"Sale. Price: {sell_price}, Total: {total_amount}"))
              
        # Record credit transactions
        if is_credit and customer_id:
            cursor.execute("""
                UPDATE customers SET credit_balance = credit_balance + ? 
                WHERE id = ?
            """, (total_amount, customer_id))
            
            cursor.execute("""
                INSERT INTO customer_transactions (id, customer_id, type, amount, date, notes)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (uuid.uuid4().hex, customer_id, "Credit Sale", total_amount, 
                  datetime.now().strftime("%Y-%m-%d %H:%M:%S"), f"Purchase from {source_name}. {notes}"))
                  
        conn.commit()
        return True, "Sale recorded successfully."

# Workers
def get_workers():
    with get_connection() as conn:
        return conn.execute("SELECT * FROM workers ORDER BY name").fetchall()

def add_worker(name, phone, salary_rate):
    with get_connection() as conn:
        try:
            wid = uuid.uuid4().hex
            conn.execute("INSERT INTO workers (id, name, phone, salary_rate, salary_balance) VALUES (?, ?, ?, ?, 0.0)", 
                         (wid, name, phone, salary_rate))
            conn.commit()
            return wid
        except sqlite3.IntegrityError:
            return None

def record_worker_transaction(worker_id, tx_type, amount, notes=""):
    if amount <= 0:
        return False, "Amount must be positive."
        
    with get_connection() as conn:
        cursor = conn.cursor()
        balance_change = amount if tx_type == "Salary Credit" else -amount
        
        cursor.execute("""
            UPDATE workers SET salary_balance = salary_balance + ? 
            WHERE id = ?
        """, (balance_change, worker_id))
        
        cursor.execute("""
            INSERT INTO worker_transactions (id, worker_id, type, amount, date, notes)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (uuid.uuid4().hex, worker_id, tx_type, amount, 
              datetime.now().strftime("%Y-%m-%d %H:%M:%S"), notes))
              
        conn.commit()
        return True, "Transaction recorded successfully."

def get_worker_transactions(worker_id=None):
    with get_connection() as conn:
        if worker_id:
            return conn.execute("""
                SELECT wt.*, w.name as worker_name 
                FROM worker_transactions wt
                JOIN workers w ON wt.worker_id = w.id
                WHERE wt.worker_id = ?
                ORDER BY wt.date DESC
            """, (worker_id,)).fetchall()
        else:
            return conn.execute("""
                SELECT wt.*, w.name as worker_name 
                FROM worker_transactions wt
                JOIN workers w ON wt.worker_id = w.id
                ORDER BY wt.date DESC
            """).fetchall()

# Customers
def get_customers():
    with get_connection() as conn:
        return conn.execute("SELECT * FROM customers ORDER BY name").fetchall()

def add_customer(name, phone):
    with get_connection() as conn:
        try:
            cid = uuid.uuid4().hex
            conn.execute("INSERT INTO customers (id, name, phone, credit_balance) VALUES (?, ?, ?, 0.0)", 
                         (cid, name, phone))
            conn.commit()
            return cid
        except sqlite3.IntegrityError:
            return None

def record_customer_payment(customer_id, amount, notes=""):
    if amount <= 0:
        return False, "Amount must be positive."
        
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE customers SET credit_balance = credit_balance - ? 
            WHERE id = ?
        """, (amount, customer_id))
        
        cursor.execute("""
            INSERT INTO customer_transactions (id, customer_id, type, amount, date, notes)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (uuid.uuid4().hex, customer_id, "Payment Received", amount, 
              datetime.now().strftime("%Y-%m-%d %H:%M:%S"), notes))
              
        conn.commit()
        return True, "Payment recorded successfully."

def get_customer_transactions(customer_id=None):
    with get_connection() as conn:
        if customer_id:
            return conn.execute("""
                SELECT ct.*, c.name as customer_name 
                FROM customer_transactions ct
                JOIN customers c ON ct.customer_id = c.id
                WHERE ct.customer_id = ?
                ORDER BY ct.date DESC
            """, (customer_id,)).fetchall()
        else:
            return conn.execute("""
                SELECT ct.*, c.name as customer_name 
                FROM customer_transactions ct
                JOIN customers c ON ct.customer_id = c.id
                ORDER BY ct.date DESC
            """).fetchall()

# Dashboard Stats
def get_dashboard_stats():
    stats = {}
    with get_connection() as conn:
        stats['total_products'] = conn.execute("SELECT COUNT(DISTINCT name) FROM inventory").fetchone()[0]
        
        # Godown valuation
        godown_info = conn.execute("""
            SELECT SUM(quantity) as total_qty, SUM(quantity * purchase_price) as total_val 
            FROM inventory WHERE type = 'godown'
        """).fetchone()
        stats['godown_qty'] = godown_info['total_qty'] or 0
        stats['godown_val'] = godown_info['total_val'] or 0.0
        
        # Shop valuation
        shop_info = conn.execute("""
            SELECT SUM(quantity) as total_qty, SUM(quantity * mrp) as total_val 
            FROM inventory WHERE type = 'shop'
        """).fetchone()
        stats['shop_qty'] = shop_info['total_qty'] or 0
        stats['shop_val'] = shop_info['total_val'] or 0.0
        
        # Sold stats
        sales_info = conn.execute("""
            SELECT COUNT(*) as sales_count, SUM(quantity) as items_sold
            FROM stock_transfers WHERE target_type = 'customer'
        """).fetchone()
        stats['sales_count'] = sales_info['sales_count'] or 0
        stats['items_sold'] = sales_info['items_sold'] or 0
        
        # Sales revenue
        revenue = conn.execute("""
            SELECT SUM(amount) FROM customer_transactions WHERE type = 'Credit Sale'
        """).fetchone()[0]
        stats['sales_revenue'] = revenue or 0.0
        
        # Worker info
        worker_info = conn.execute("""
            SELECT 
                SUM(CASE WHEN salary_balance > 0 THEN salary_balance ELSE 0 END) as owed_salary,
                SUM(CASE WHEN salary_balance < 0 THEN ABS(salary_balance) ELSE 0 END) as advance_credit
            FROM workers
        """).fetchone()
        stats['worker_owed'] = worker_info['owed_salary'] or 0.0
        stats['worker_advance'] = worker_info['advance_credit'] or 0.0
        
        # Customer credit
        customer_credit = conn.execute("SELECT SUM(credit_balance) FROM customers").fetchone()[0]
        stats['customer_credit'] = customer_credit or 0.0
        
    return stats

init_db()
