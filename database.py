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
    
    # Enable foreign keys
    cursor.execute("PRAGMA foreign_keys = ON;")
    
    # Create tables
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS godowns (
        id TEXT PRIMARY KEY,
        name TEXT UNIQUE NOT NULL,
        location TEXT
    )""")
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS shops (
        id TEXT PRIMARY KEY,
        name TEXT UNIQUE NOT NULL,
        location TEXT
    )""")
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS products (
        id TEXT PRIMARY KEY,
        name TEXT UNIQUE NOT NULL,
        sku TEXT UNIQUE,
        description TEXT
    )""")
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS godown_inventory (
        godown_id TEXT,
        product_id TEXT,
        purchase_price REAL DEFAULT 0.0,
        mrp REAL DEFAULT 0.0,
        quantity INTEGER DEFAULT 0,
        PRIMARY KEY (godown_id, product_id),
        FOREIGN KEY(godown_id) REFERENCES godowns(id) ON DELETE CASCADE,
        FOREIGN KEY(product_id) REFERENCES products(id) ON DELETE CASCADE
    )""")
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS shop_inventory (
        shop_id TEXT,
        product_id TEXT,
        purchase_price REAL DEFAULT 0.0,
        mrp REAL DEFAULT 0.0,
        quantity INTEGER DEFAULT 0,
        PRIMARY KEY (shop_id, product_id),
        FOREIGN KEY(shop_id) REFERENCES shops(id) ON DELETE CASCADE,
        FOREIGN KEY(product_id) REFERENCES products(id) ON DELETE CASCADE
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
        type TEXT NOT NULL, -- 'Salary Credit' (Earned), 'Payout' (Paid), 'Advance' (Credit Given)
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
        type TEXT NOT NULL, -- 'Credit Sale', 'Payment Received'
        amount REAL NOT NULL,
        date TEXT NOT NULL,
        notes TEXT,
        FOREIGN KEY(customer_id) REFERENCES customers(id) ON DELETE CASCADE
    )""")
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS stock_transfers (
        id TEXT PRIMARY KEY,
        source_type TEXT NOT NULL, -- 'godown' or 'shop'
        source_id TEXT NOT NULL,
        target_type TEXT NOT NULL, -- 'godown' or 'shop'
        target_id TEXT NOT NULL,
        product_id TEXT NOT NULL,
        quantity INTEGER NOT NULL,
        date TEXT NOT NULL,
        notes TEXT,
        FOREIGN KEY(product_id) REFERENCES products(id) ON DELETE CASCADE
    )""")

    # Seed data if empty
    cursor.execute("SELECT COUNT(*) FROM products")
    if cursor.fetchone()[0] == 0:
        seed_data(cursor)
        
    conn.commit()
    conn.close()

def seed_data(cursor):
    # Products
    prods = [
        (uuid.uuid4().hex, "Tejas Lal Tikha 100g", "TLT-100", "Spicy red chili powder"),
        (uuid.uuid4().hex, "Tejas Garam Masala 50g", "TGM-050", "Traditional spice blend"),
        (uuid.uuid4().hex, "Tejas Haldi Powder 200g", "THP-200", "Turmeric powder"),
        (uuid.uuid4().hex, "Tejas Dhaniya Powder 200g", "TDP-200", "Coriander powder"),
        (uuid.uuid4().hex, "Tejas Biryani Masala 50g", "TBM-050", "Biryani spice blend")
    ]
    cursor.executemany("INSERT INTO products VALUES (?, ?, ?, ?)", prods)
    
    # Godowns
    gds = [
        (uuid.uuid4().hex, "Main Godown A", "MIDC Area, Sector 2"),
        (uuid.uuid4().hex, "South Warehouse B", "Industrial Zone, Block C")
    ]
    cursor.executemany("INSERT INTO godowns VALUES (?, ?, ?)", gds)
    
    # Shops
    sps = [
        (uuid.uuid4().hex, "Tejas Masale Outlet 1", "City Center Market"),
        (uuid.uuid4().hex, "Tejas Masale Outlet 2", "Station Road Corner")
    ]
    cursor.executemany("INSERT INTO shops VALUES (?, ?, ?)", sps)
    
    # Populate Godown Inventory
    for g_id, _, _ in gds:
        for p_id, p_name, _, _ in prods:
            qty = 1000 if "100g" in p_name or "50g" in p_name else 500
            purchase = 40.0 if "100g" in p_name else (25.0 if "50g" in p_name else 70.0)
            mrp = 55.0 if "100g" in p_name else (35.0 if "50g" in p_name else 95.0)
            cursor.execute("""
                INSERT INTO godown_inventory (godown_id, product_id, purchase_price, mrp, quantity)
                VALUES (?, ?, ?, ?, ?)
            """, (g_id, p_id, purchase, mrp, qty))

    # Populate Shop Inventory (smaller quantities)
    for s_id, _, _ in sps:
        for p_id, p_name, _, _ in prods:
            qty = 50 if "100g" in p_name or "50g" in p_name else 30
            purchase = 40.0 if "100g" in p_name else (25.0 if "50g" in p_name else 70.0)
            mrp = 55.0 if "100g" in p_name else (35.0 if "50g" in p_name else 95.0)
            cursor.execute("""
                INSERT INTO shop_inventory (shop_id, product_id, purchase_price, mrp, quantity)
                VALUES (?, ?, ?, ?, ?)
            """, (s_id, p_id, purchase, mrp, qty))

    # Workers
    wrks = [
        (uuid.uuid4().hex, "Rohan Sharma", "9876543210", 15000.0, 0.0),
        (uuid.uuid4().hex, "Amit Patil", "9822334455", 12000.0, -1500.0) # Given credit/advance of 1500
    ]
    cursor.executemany("INSERT INTO workers VALUES (?, ?, ?, ?, ?)", wrks)
    
    # Add Amit Patil's advance transaction
    cursor.execute("""
        INSERT INTO worker_transactions (id, worker_id, type, amount, date, notes)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (uuid.uuid4().hex, wrks[1][0], "Advance", 1500.0, datetime.now().strftime("%Y-%m-%d"), "Advance for festival"))
    
    # Customers
    custs = [
        (uuid.uuid4().hex, "Kiran General Store", "9988776655", 4500.0), # owes 4500
        (uuid.uuid4().hex, "Ramesh Kirana", "9123456789", 0.0)
    ]
    cursor.executemany("INSERT INTO customers VALUES (?, ?, ?, ?)", custs)
    
    # Add Kiran transaction
    cursor.execute("""
        INSERT INTO customer_transactions (id, customer_id, type, amount, date, notes)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (uuid.uuid4().hex, custs[0][0], "Credit Sale", 4500.0, datetime.now().strftime("%Y-%m-%d"), "Purchase order #552"))

# CRUD Functions for Products
def get_products():
    with get_connection() as conn:
        return conn.execute("SELECT * FROM products ORDER BY name").fetchall()

def add_product(name, sku, description=""):
    with get_connection() as conn:
        try:
            pid = uuid.uuid4().hex
            conn.execute("INSERT INTO products (id, name, sku, description) VALUES (?, ?, ?, ?)", 
                         (pid, name, sku, description))
            conn.commit()
            return pid
        except sqlite3.IntegrityError:
            return None

# Inventory Management
def get_godown_inventory(godown_id=None):
    with get_connection() as conn:
        if godown_id:
            return conn.execute("""
                SELECT g.name as godown_name, p.name as product_name, p.sku, gi.* 
                FROM godown_inventory gi
                JOIN godowns g ON gi.godown_id = g.id
                JOIN products p ON gi.product_id = p.id
                WHERE gi.godown_id = ?
                ORDER BY p.name
            """, (godown_id,)).fetchall()
        else:
            return conn.execute("""
                SELECT g.name as godown_name, p.name as product_name, p.sku, gi.* 
                FROM godown_inventory gi
                JOIN godowns g ON gi.godown_id = g.id
                JOIN products p ON gi.product_id = p.id
                ORDER BY g.name, p.name
            """).fetchall()

def get_shop_inventory(shop_id=None):
    with get_connection() as conn:
        if shop_id:
            return conn.execute("""
                SELECT s.name as shop_name, p.name as product_name, p.sku, si.* 
                FROM shop_inventory si
                JOIN shops s ON si.shop_id = s.id
                JOIN products p ON si.product_id = p.id
                WHERE si.shop_id = ?
                ORDER BY p.name
            """, (shop_id,)).fetchall()
        else:
            return conn.execute("""
                SELECT s.name as shop_name, p.name as product_name, p.sku, si.* 
                FROM shop_inventory si
                JOIN shops s ON si.shop_id = s.id
                JOIN products p ON si.product_id = p.id
                ORDER BY s.name, p.name
            """).fetchall()

def update_inventory_price_qty(inv_type, loc_id, prod_id, purchase_price, mrp, quantity):
    table = "godown_inventory" if inv_type == "godown" else "shop_inventory"
    id_col = "godown_id" if inv_type == "godown" else "shop_id"
    with get_connection() as conn:
        # Check if exists
        exists = conn.execute(f"SELECT 1 FROM {table} WHERE {id_col} = ? AND product_id = ?", (loc_id, prod_id)).fetchone()
        if exists:
            conn.execute(f"""
                UPDATE {table} SET purchase_price = ?, mrp = ?, quantity = ? 
                WHERE {id_col} = ? AND product_id = ?
            """, (purchase_price, mrp, quantity, loc_id, prod_id))
        else:
            conn.execute(f"""
                INSERT INTO {table} ({id_col}, product_id, purchase_price, mrp, quantity)
                VALUES (?, ?, ?, ?, ?)
            """, (loc_id, prod_id, purchase_price, mrp, quantity))
        conn.commit()

# Transfer system
def transfer_stock(source_type, source_id, target_type, target_id, product_id, quantity, operator="System"):
    """
    Transfers stock between godown and shop, or shop and shop, etc.
    """
    if quantity <= 0:
        return False, "Quantity must be greater than zero."
        
    src_table = "godown_inventory" if source_type == "godown" else "shop_inventory"
    src_id_col = "godown_id" if source_type == "godown" else "shop_id"
    
    tgt_table = "godown_inventory" if target_type == "godown" else "shop_inventory"
    tgt_id_col = "godown_id" if target_type == "godown" else "shop_id"
    
    with get_connection() as conn:
        cursor = conn.cursor()
        
        # 1. Check if source has enough stock
        src_stock = cursor.execute(f"""
            SELECT quantity, purchase_price, mrp FROM {src_table} 
            WHERE {src_id_col} = ? AND product_id = ?
        """, (source_id, product_id)).fetchone()
        
        if not src_stock or src_stock['quantity'] < quantity:
            avail = src_stock['quantity'] if src_stock else 0
            return False, f"Insufficient stock. Available: {avail}, Requested: {quantity}"
            
        purchase_price = src_stock['purchase_price']
        mrp = src_stock['mrp']
        
        # 2. Subtract from source
        cursor.execute(f"""
            UPDATE {src_table} SET quantity = quantity - ? 
            WHERE {src_id_col} = ? AND product_id = ?
        """, (quantity, source_id, product_id))
        
        # 3. Add to target
        tgt_stock = cursor.execute(f"""
            SELECT 1 FROM {tgt_table} WHERE {tgt_id_col} = ? AND product_id = ?
        """, (target_id, product_id)).fetchone()
        
        if tgt_stock:
            cursor.execute(f"""
                UPDATE {tgt_table} SET quantity = quantity + ? 
                WHERE {tgt_id_col} = ? AND product_id = ?
            """, (quantity, target_id, product_id))
        else:
            cursor.execute(f"""
                INSERT INTO {tgt_table} ({tgt_id_col}, product_id, purchase_price, mrp, quantity)
                VALUES (?, ?, ?, ?, ?)
            """, (target_id, product_id, purchase_price, mrp, quantity))
            
        # 4. Record Transfer Log
        cursor.execute("""
            INSERT INTO stock_transfers (id, source_type, source_id, target_type, target_id, product_id, quantity, date, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (uuid.uuid4().hex, source_type, source_id, target_type, target_id, product_id, quantity, 
              datetime.now().strftime("%Y-%m-%d %H:%M:%S"), f"Transferred by {operator}"))
              
        conn.commit()
        return True, "Transfer completed successfully."

# Sales system (Shop to Customer)
def record_sale(shop_id, customer_id, product_id, quantity, sell_price, is_credit=True, notes=""):
    if quantity <= 0:
        return False, "Quantity must be greater than zero."
        
    with get_connection() as conn:
        cursor = conn.cursor()
        
        # Check shop inventory
        stock = cursor.execute("""
            SELECT quantity, purchase_price FROM shop_inventory 
            WHERE shop_id = ? AND product_id = ?
        """, (shop_id, product_id)).fetchone()
        
        if not stock or stock['quantity'] < quantity:
            avail = stock['quantity'] if stock else 0
            return False, f"Insufficient stock in shop. Available: {avail}"
            
        # Subtract stock
        cursor.execute("""
            UPDATE shop_inventory SET quantity = quantity - ? 
            WHERE shop_id = ? AND product_id = ?
        """, (quantity, shop_id, product_id))
        
        total_amount = sell_price * quantity
        
        # Record transfer log as customer sale
        cursor.execute("""
            INSERT INTO stock_transfers (id, source_type, source_id, target_type, target_id, product_id, quantity, date, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (uuid.uuid4().hex, "shop", shop_id, "customer", customer_id, product_id, quantity,
              datetime.now().strftime("%Y-%m-%d %H:%M:%S"), f"Sale. Price: {sell_price}, Total: {total_amount}"))
              
        # If sold on credit, update customer credit balance and record transaction
        if is_credit and customer_id:
            cursor.execute("""
                UPDATE customers SET credit_balance = credit_balance + ? 
                WHERE id = ?
            """, (total_amount, customer_id))
            
            cursor.execute("""
                INSERT INTO customer_transactions (id, customer_id, type, amount, date, notes)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (uuid.uuid4().hex, customer_id, "Credit Sale", total_amount, 
                  datetime.now().strftime("%Y-%m-%d %H:%M:%S"), f"Purchase from shop. {notes}"))
        
        conn.commit()
        return True, "Sale recorded successfully."

# Worker Management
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
    """
    tx_type: 
    - 'Salary Credit': Worker earned salary (increases balance, i.e., we owe them more)
    - 'Payout': We paid worker salary (decreases balance)
    - 'Advance': We gave them credit/advance (decreases balance, can make it negative)
    """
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

# Customer Management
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
        
        # Deduct credit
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

# Location Lists
def get_godowns():
    with get_connection() as conn:
        return conn.execute("SELECT * FROM godowns ORDER BY name").fetchall()

def get_shops():
    with get_connection() as conn:
        return conn.execute("SELECT * FROM shops ORDER BY name").fetchall()

def add_godown(name, location=""):
    with get_connection() as conn:
        try:
            gid = uuid.uuid4().hex
            conn.execute("INSERT INTO godowns (id, name, location) VALUES (?, ?, ?)", (gid, name, location))
            conn.commit()
            return gid
        except sqlite3.IntegrityError:
            return None

def add_shop(name, location=""):
    with get_connection() as conn:
        try:
            sid = uuid.uuid4().hex
            conn.execute("INSERT INTO shops (id, name, location) VALUES (?, ?, ?)", (sid, name, location))
            conn.commit()
            return sid
        except sqlite3.IntegrityError:
            return None

# General Stats for Dashboard
def get_dashboard_stats():
    stats = {}
    with get_connection() as conn:
        # Total distinct goods
        stats['total_products'] = conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]
        
        # Godown Inventory Valuation & Qty
        godown_info = conn.execute("""
            SELECT SUM(quantity) as total_qty, SUM(quantity * purchase_price) as total_val 
            FROM godown_inventory
        """).fetchone()
        stats['godown_qty'] = godown_info['total_qty'] or 0
        stats['godown_val'] = godown_info['total_val'] or 0.0
        
        # Shop Inventory Valuation & Qty
        shop_info = conn.execute("""
            SELECT SUM(quantity) as total_qty, SUM(quantity * mrp) as total_val 
            FROM shop_inventory
        """).fetchone()
        stats['shop_qty'] = shop_info['total_qty'] or 0
        stats['shop_val'] = shop_info['total_val'] or 0.0
        
        # Sold Goods info from stock_transfers (from shop to customer)
        sales_info = conn.execute("""
            SELECT COUNT(*) as sales_count, SUM(quantity) as items_sold
            FROM stock_transfers
            WHERE target_type = 'customer'
        """).fetchone()
        stats['sales_count'] = sales_info['sales_count'] or 0
        stats['items_sold'] = sales_info['items_sold'] or 0
        
        # Total sales revenue
        revenue = conn.execute("""
            SELECT SUM(amount) FROM customer_transactions WHERE type = 'Credit Sale'
        """).fetchone()[0]
        stats['sales_revenue'] = revenue or 0.0
        
        # Workers credits/balances
        # Negative balance means we gave worker advance (credit), positive means we owe salary
        worker_info = conn.execute("""
            SELECT 
                SUM(CASE WHEN salary_balance > 0 THEN salary_balance ELSE 0 END) as owed_salary,
                SUM(CASE WHEN salary_balance < 0 THEN ABS(salary_balance) ELSE 0 END) as advance_credit
            FROM workers
        """).fetchone()
        stats['worker_owed'] = worker_info['owed_salary'] or 0.0
        stats['worker_advance'] = worker_info['advance_credit'] or 0.0
        
        # Total Customer Credit outstanding
        customer_credit = conn.execute("SELECT SUM(credit_balance) FROM customers").fetchone()[0]
        stats['customer_credit'] = customer_credit or 0.0
        
    return stats

# Initialize when imported
init_db()
