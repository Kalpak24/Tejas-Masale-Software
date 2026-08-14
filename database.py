import sqlite3
import os
import sys
import shutil
import uuid
from datetime import datetime, timedelta

def get_persistent_path(filename):
    if getattr(sys, 'frozen', False):
        # Running inside PyInstaller executable. Put files in same directory as the executable.
        base_dir = os.path.dirname(sys.executable)
        target_path = os.path.join(base_dir, filename)
        # If the file does not exist, copy from the bundled temporary resources folder (sys._MEIPASS)
        if not os.path.exists(target_path):
            bundled_file = os.path.join(sys._MEIPASS, filename)
            if os.path.exists(bundled_file):
                try:
                    shutil.copy2(bundled_file, target_path)
                except Exception as e:
                    print(f"Failed to copy bundled seed file {filename}: {e}")
        return target_path
    else:
        # Running in development environment. Put files in current source directory.
        return os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)

DB_FILE = get_persistent_path("tejas_masala.db")

def get_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("PRAGMA foreign_keys = ON;")
    
    # System logs table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS system_logs (
        id TEXT PRIMARY KEY,
        timestamp TEXT NOT NULL,
        category TEXT NOT NULL,      -- 'LOCATIONS', 'INVENTORY', 'TRANSFERS', 'SALES', 'WORKERS', 'CUSTOMERS', 'SYNC'
        action TEXT NOT NULL,
        details TEXT NOT NULL,
        operator TEXT DEFAULT 'System'
    )""")
    
    # Locations Table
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
        product_type TEXT DEFAULT '', -- variety/grade like W-180
        location_type TEXT NOT NULL,
        location_name TEXT NOT NULL,
        PRIMARY KEY (name, product_type, location_type, location_name)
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
        product_type TEXT DEFAULT '',
        quantity INTEGER NOT NULL,
        date TEXT NOT NULL,
        notes TEXT
    )""")

    conn.commit()
    conn.close()

# Activity Logging helper
def log_activity(category, action, details, operator="System"):
    try:
        with get_connection() as conn:
            conn.execute("""
                INSERT INTO system_logs (id, timestamp, category, action, details, operator)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                uuid.uuid4().hex,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                category,
                action,
                details,
                operator
            ))
            conn.commit()
    except Exception as e:
        print(f"Failed to write log: {e}")

def log_deleted_record(table_name, record):
    """
    Appends a deleted database record to a secure, password-protected Excel file
    'tejas_deleted_data.xlsx'.
    """
    import openpyxl
    from openpyxl.styles.protection import Protection
    from datetime import datetime
    
    file_path = get_persistent_path("tejas_deleted_data.xlsx")
    
    # 1. Create or load workbook
    is_new = not os.path.exists(file_path)
    if is_new:
        wb = openpyxl.Workbook()
    else:
        try:
            wb = openpyxl.load_workbook(file_path)
        except Exception:
            wb = openpyxl.Workbook()
            is_new = True
            
    # 2. Select or create sheet
    if table_name == "locations":
        sheet_name = "Deleted Locations"
        headers = ["ID", "Type", "Location Name", "Address / Details", "Deletion Timestamp"]
        row_data = [
            record["id"],
            record["type"],
            record["name"],
            record["address"] or "",
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ]
    elif table_name == "inventory":
        sheet_name = "Deleted Inventory"
        headers = ["Product Name", "Purchase Price", "MRP", "Quantity", "Variety / Grade", "Location Type", "Location Name", "Deletion Timestamp"]
        row_data = [
            record["name"],
            record["purchase_price"],
            record["mrp"],
            record["quantity"],
            record["product_type"] or "",
            record["location_type"],
            record["location_name"],
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ]
    else:
        return

    # Handle sheet setup
    if is_new:
        ws = wb.active
        ws.title = sheet_name
        ws.append(headers)
        for col_num in range(1, len(headers) + 1):
            cell = ws.cell(row=1, column=col_num)
            cell.font = openpyxl.styles.Font(bold=True)
    else:
        if sheet_name not in wb.sheetnames:
            ws = wb.create_sheet(title=sheet_name)
            ws.append(headers)
            for col_num in range(1, len(headers) + 1):
                cell = ws.cell(row=1, column=col_num)
                cell.font = openpyxl.styles.Font(bold=True)
        else:
            ws = wb[sheet_name]
            
    # 3. Append row
    ws.append(row_data)
    
    # 4. Lock all cells and enable protection on the sheet
    ws.protection.sheet = True
    ws.protection.password = "1234"
    ws.protection.enable()
    
    # Set lock style for every cell in the worksheet
    for row in ws.iter_rows():
        for cell in row:
            cell.protection = Protection(locked=True)
            
    # Autofit columns
    for col in ws.columns:
        max_len = max(len(str(cell.value or '')) for cell in col)
        col_letter = openpyxl.utils.get_column_letter(col[0].column)
        ws.column_dimensions[col_letter].width = max(max_len + 3, 10)
        
    # 5. Save
    try:
        wb.save(file_path)
    except Exception as e:
        print(f"Error saving deleted records Excel: {e}")

def get_system_logs():
    with get_connection() as conn:
        return conn.execute("SELECT * FROM system_logs ORDER BY timestamp DESC").fetchall()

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
            log_activity("LOCATIONS", "Location Created", f"Added {item_type} '{name}' at {address or 'N/A'}")
            return lid
        except sqlite3.IntegrityError:
            return None

def update_location(loc_id, item_type, name, address=""):
    # Fetch old name for logging
    old_name = ""
    with get_connection() as conn:
        row = conn.execute("SELECT name FROM locations WHERE id = ?", (loc_id,)).fetchone()
        if row:
            old_name = row['name']
            
    with get_connection() as conn:
        try:
            conn.execute("UPDATE locations SET type = ?, name = ?, address = ? WHERE id = ?", 
                         (item_type, name, address, loc_id))
            conn.commit()
            log_activity("LOCATIONS", "Location Updated", f"Updated location '{old_name}' -> type: {item_type}, name: {name}, address: {address}")
            return True
        except sqlite3.IntegrityError:
            return False

def delete_location(loc_id):
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM locations WHERE id = ?", (loc_id,)).fetchone()
        if row:
            log_deleted_record("locations", row)
            old_name = f"{row['type']} '{row['name']}'"
            conn.execute("DELETE FROM locations WHERE id = ?", (loc_id,))
            conn.commit()
            log_activity("LOCATIONS", "Location Deleted", f"Deleted {old_name}")

# Inventory CRUD
def get_inventory():
    with get_connection() as conn:
        return conn.execute("SELECT * FROM inventory ORDER BY location_type, location_name, name").fetchall()

def update_inventory(name, purchase_price, mrp, quantity, product_type, location_type, location_name):
    with get_connection() as conn:
        exists = conn.execute("""
            SELECT quantity FROM inventory 
            WHERE name = ? AND product_type = ? AND location_type = ? AND location_name = ?
        """, (name, product_type, location_type, location_name)).fetchone()
        
        if exists:
            old_qty = exists['quantity']
            conn.execute("""
                UPDATE inventory SET purchase_price = ?, mrp = ?, quantity = ?
                WHERE name = ? AND product_type = ? AND location_type = ? AND location_name = ?
            """, (purchase_price, mrp, quantity, name, product_type, location_type, location_name))
            log_activity("INVENTORY", "Stock Updated", f"Updated stock for '{name}' ({product_type}) at {location_type} '{location_name}'. Qty changed from {old_qty} to {quantity}. P-Price: Rs.{purchase_price}, MRP: Rs.{mrp}")
        else:
            conn.execute("""
                INSERT INTO inventory (name, purchase_price, mrp, quantity, product_type, location_type, location_name)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (name, purchase_price, mrp, quantity, product_type, location_type, location_name))
            log_activity("INVENTORY", "Stock Created", f"Added new stock record: {quantity} items of '{name}' ({product_type}) in {location_type} '{location_name}'. P-Price: Rs.{purchase_price}, MRP: Rs.{mrp}")
        conn.commit()

def delete_inventory_item(name, product_type, location_type, location_name):
    with get_connection() as conn:
        row = conn.execute("""
            SELECT * FROM inventory 
            WHERE name = ? AND product_type = ? AND location_type = ? AND location_name = ?
        """, (name, product_type, location_type, location_name)).fetchone()
        if row:
            log_deleted_record("inventory", row)
            conn.execute("""
                DELETE FROM inventory 
                WHERE name = ? AND product_type = ? AND location_type = ? AND location_name = ?
            """, (name, product_type, location_type, location_name))
            conn.commit()
            log_activity("INVENTORY", "Stock Deleted", f"Deleted inventory record: '{name}' ({product_type}) from {location_type} '{location_name}'")

# Helper queries
def get_location_names(item_type):
    with get_connection() as conn:
        rows = conn.execute("SELECT name FROM locations WHERE type = ? ORDER BY name", (item_type,)).fetchall()
        return [r['name'] for r in rows]

def get_product_names():
    with get_connection() as conn:
        rows = conn.execute("SELECT DISTINCT name FROM inventory ORDER BY name").fetchall()
        return [r['name'] for r in rows]

def get_product_types(product_name):
    with get_connection() as conn:
        rows = conn.execute("SELECT DISTINCT product_type FROM inventory WHERE name = ?", (product_name,)).fetchall()
        return [r['product_type'] for r in rows]

# Transfer logic (supports godown, shop, cold storage)
def transfer_stock(source_type, source_name, target_type, target_name, product_name, product_type, quantity, operator="System"):
    if quantity <= 0:
        return False, "Quantity must be greater than zero."
        
    with get_connection() as conn:
        cursor = conn.cursor()
        
        # 1. Check source stock
        src_stock = cursor.execute("""
            SELECT quantity, purchase_price, mrp FROM inventory 
            WHERE name = ? AND product_type = ? AND location_type = ? AND location_name = ?
        """, (product_name, product_type, source_type, source_name)).fetchone()
        
        if not src_stock or src_stock['quantity'] < quantity:
            avail = src_stock['quantity'] if src_stock else 0
            return False, f"Insufficient stock in source. Available: {avail}"
            
        purchase_price = src_stock['purchase_price']
        mrp = src_stock['mrp']
        
        # 2. Subtract from source
        cursor.execute("""
            UPDATE inventory SET quantity = quantity - ? 
            WHERE name = ? AND product_type = ? AND location_type = ? AND location_name = ?
        """, (quantity, product_name, product_type, source_type, source_name))
        
        # 3. Add to target
        tgt_stock = cursor.execute("""
            SELECT 1 FROM inventory 
            WHERE name = ? AND product_type = ? AND location_type = ? AND location_name = ?
        """, (product_name, product_type, target_type, target_name)).fetchone()
        
        if tgt_stock:
            cursor.execute("""
                UPDATE inventory SET quantity = quantity + ? 
                WHERE name = ? AND product_type = ? AND location_type = ? AND location_name = ?
            """, (quantity, product_name, product_type, target_type, target_name))
        else:
            cursor.execute("""
                INSERT INTO inventory (name, purchase_price, mrp, quantity, product_type, location_type, location_name)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (product_name, purchase_price, mrp, quantity, product_type, target_type, target_name))
            
        # 4. Log transfer
        cursor.execute("""
            INSERT INTO stock_transfers (id, source_type, source_name, target_type, target_name, product_name, product_type, quantity, date, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (uuid.uuid4().hex, source_type, source_name, target_type, target_name, product_name, product_type, quantity,
              datetime.now().strftime("%Y-%m-%d %H:%M:%S"), f"Transferred by {operator}"))
              
        conn.commit()
        log_activity("TRANSFERS", "Stock Transferred", f"Moved {quantity} of '{product_name}' ({product_type}) from {source_type} '{source_name}' to {target_type} '{target_name}' (Operator: {operator})")
        return True, "Transfer completed successfully."

# Sales logic (Shop/Cold Storage to Customer)
def record_sale(source_type, source_name, customer_id, product_name, product_type, quantity, sell_price, is_credit=True, notes=""):
    if quantity <= 0:
        return False, "Quantity must be greater than zero."
        
    with get_connection() as conn:
        cursor = conn.cursor()
        
        # Check source stock
        stock = cursor.execute("""
            SELECT quantity, purchase_price FROM inventory 
            WHERE name = ? AND product_type = ? AND location_type = ? AND location_name = ?
        """, (product_name, product_type, source_type, source_name)).fetchone()
        
        if not stock or stock['quantity'] < quantity:
            avail = stock['quantity'] if stock else 0
            return False, f"Insufficient stock. Available: {avail}"
            
        # Subtract stock
        cursor.execute("""
            UPDATE inventory SET quantity = quantity - ? 
            WHERE name = ? AND product_type = ? AND location_type = ? AND location_name = ?
        """, (quantity, product_name, product_type, source_type, source_name))
        
        total_amount = sell_price * quantity
        
        # Log sale
        customer_name = "Walk-in"
        if customer_id:
            cust = cursor.execute("SELECT name FROM customers WHERE id = ?", (customer_id,)).fetchone()
            if cust:
                customer_name = cust['name']
                
        cursor.execute("""
            INSERT INTO stock_transfers (id, source_type, source_name, target_type, target_name, product_name, product_type, quantity, date, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (uuid.uuid4().hex, source_type, source_name, "customer", customer_name, product_name, product_type, quantity,
              datetime.now().strftime("%Y-%m-%d %H:%M:%S"), f"Sale (Credit). Price: {sell_price}, Total: {total_amount}" if is_credit else f"Sale (Cash). Price: {sell_price}, Total: {total_amount}"))
              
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
        log_activity("SALES", "Sale Logged", f"Sold {quantity} of '{product_name}' ({product_type}) from {source_type} '{source_name}' to customer '{customer_name}' at Rs.{sell_price}/item/kg (Total: Rs.{total_amount}). Credit: {is_credit}")
        return True, "Sale recorded successfully."

# Stock Settlement logic (Direct deduction of small stock quantity)
def record_settlement(source_type, source_name, product_name, product_type, quantity, notes=""):
    if quantity <= 0:
        return False, "Quantity must be greater than zero."
        
    with get_connection() as conn:
        cursor = conn.cursor()
        
        # Check source stock
        stock = cursor.execute("""
            SELECT quantity FROM inventory 
            WHERE name = ? AND product_type = ? AND location_type = ? AND location_name = ?
        """, (product_name, product_type, source_type, source_name)).fetchone()
        
        if not stock or stock['quantity'] < quantity:
            avail = stock['quantity'] if stock else 0
            return False, f"Insufficient stock. Available: {avail}"
            
        # Subtract stock
        cursor.execute("""
            UPDATE inventory SET quantity = quantity - ? 
            WHERE name = ? AND product_type = ? AND location_type = ? AND location_name = ?
        """, (quantity, product_name, product_type, source_type, source_name))
        
        # Log transfer/settlement in stock_transfers
        cursor.execute("""
            INSERT INTO stock_transfers (id, source_type, source_name, target_type, target_name, product_name, product_type, quantity, date, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (uuid.uuid4().hex, source_type, source_name, "settlement", "Small Qty Settlement", product_name, product_type, quantity,
              datetime.now().strftime("%Y-%m-%d %H:%M:%S"), notes or "Stock settled (small quantity sale)"))
              
        conn.commit()
        log_activity("SALES", "Stock Settled", f"Settled {quantity} of '{product_name}' ({product_type}) from {source_type} '{source_name}' - Notes: {notes}")
        return True, "Stock settled successfully."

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
            log_activity("WORKERS", "Worker Registered", f"Registered worker '{name}' with monthly salary rate Rs.{salary_rate}")
            return wid
        except sqlite3.IntegrityError:
            return None

def record_worker_transaction(worker_id, tx_type, amount, notes=""):
    if amount <= 0:
        return False, "Amount must be positive."
        
    # Get name for logs
    wname = ""
    with get_connection() as conn:
        row = conn.execute("SELECT name FROM workers WHERE id = ?", (worker_id,)).fetchone()
        if row:
            wname = row['name']
            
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
        log_activity("WORKERS", "Worker Balance Updated", f"Logged worker transaction '{tx_type}' for {wname or 'Unknown'} - Amount: Rs.{amount}. Notes: {notes or 'N/A'}")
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
            log_activity("CUSTOMERS", "Customer Registered", f"Registered customer '{name}', Phone: {phone or 'N/A'}")
            return cid
        except sqlite3.IntegrityError:
            return None

def record_customer_payment(customer_id, amount, notes=""):
    if amount <= 0:
        return False, "Amount must be positive."
        
    cname = ""
    with get_connection() as conn:
        row = conn.execute("SELECT name FROM customers WHERE id = ?", (customer_id,)).fetchone()
        if row:
            cname = row['name']
            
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
        log_activity("CUSTOMERS", "Payment Received", f"Received payment of Rs.{amount} from customer '{cname or 'Unknown'}'. Notes: {notes or 'N/A'}")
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
        stats['total_products'] = conn.execute("SELECT COUNT(DISTINCT name || '||' || product_type) FROM inventory").fetchone()[0]
        
        # Godown valuation
        godown_info = conn.execute("""
            SELECT SUM(quantity) as total_qty, SUM(quantity * purchase_price) as total_val 
            FROM inventory WHERE location_type = 'godown'
        """).fetchone()
        stats['godown_qty'] = godown_info['total_qty'] or 0
        stats['godown_val'] = godown_info['total_val'] or 0.0
        
        # Shop valuation
        shop_info = conn.execute("""
            SELECT SUM(quantity) as total_qty, SUM(quantity * mrp) as total_val 
            FROM inventory WHERE location_type = 'shop'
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
        
        # Sales revenue parsing from stock transfers
        sales_transfers = conn.execute("""
            SELECT quantity, date, notes, product_name, product_type, source_type, source_name
            FROM stock_transfers WHERE target_type = 'customer'
        """).fetchall()
        
        total_rev = 0.0
        today_rev = 0.0
        weekly_rev = 0.0
        monthly_rev = 0.0
        
        now = datetime.now()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        seven_days_ago = now - timedelta(days=7)
        thirty_days_ago = now - timedelta(days=30)
        
        for r in sales_transfers:
            qty = r['quantity'] or 0
            date_str = r['date']
            notes = r['notes'] or ""
            
            # Try parsing total price from notes
            amount = None
            if "Total:" in notes:
                try:
                    parts = notes.split("Total:")
                    amount = float(parts[-1].strip().replace(",", ""))
                except Exception:
                    pass
            
            # Fallback to look up MRP in inventory
            if amount is None:
                mrp_row = conn.execute("""
                    SELECT mrp FROM inventory 
                    WHERE name = ? AND product_type = ? AND location_type = ? AND location_name = ?
                """, (r['product_name'], r['product_type'], r['source_type'], r['source_name'])).fetchone()
                if mrp_row:
                    amount = qty * mrp_row['mrp']
                else:
                    mrp_any = conn.execute("SELECT mrp FROM inventory WHERE name = ? LIMIT 1", (r['product_name'],)).fetchone()
                    if mrp_any:
                        amount = qty * mrp_any['mrp']
                    else:
                        amount = qty * 100.0
            
            # Parse datetime
            try:
                dt = datetime.strptime(date_str[:19], "%Y-%m-%d %H:%M:%S")
            except Exception:
                try:
                    dt = datetime.strptime(date_str[:10], "%Y-%m-%d")
                except Exception:
                    dt = now
            
            total_rev += amount
            if dt >= today_start:
                today_rev += amount
            if dt >= seven_days_ago:
                weekly_rev += amount
            if dt >= thirty_days_ago:
                monthly_rev += amount
                
        stats['sales_revenue'] = total_rev
        stats['today_sales'] = today_rev
        stats['weekly_sales'] = weekly_rev
        stats['monthly_sales'] = monthly_rev
        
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
        
        # Daily sales for the last 7 days
        daily_sales_rows = conn.execute("""
            SELECT SUBSTR(date, 1, 10) as day, COUNT(*) as tx_count, SUM(quantity) as items_sold
            FROM stock_transfers
            WHERE target_type = 'customer'
            GROUP BY day
            ORDER BY day ASC
            LIMIT 7
        """).fetchall()
        stats['daily_sales'] = [dict(r) for r in daily_sales_rows]

        # Location valuation stats
        loc_rows = conn.execute("""
            SELECT location_type, location_name, SUM(quantity) as total_qty,
                   SUM(quantity * CASE WHEN location_type = 'godown' THEN purchase_price ELSE mrp END) as total_val
            FROM inventory
            GROUP BY location_type, location_name
            ORDER BY total_val DESC
        """).fetchall()
        
        grand_total_val = sum(r['total_val'] for r in loc_rows if r['total_val']) or 0.0
        
        locations_stats = []
        for r in loc_rows:
            val = r['total_val'] or 0.0
            qty = r['total_qty'] or 0
            pct = (val / grand_total_val * 100) if grand_total_val > 0 else 0.0
            locations_stats.append({
                'type': r['location_type'],
                'name': r['location_name'],
                'total_qty': qty,
                'total_val': val,
                'percentage': round(pct, 1)
            })
        stats['location_stats'] = locations_stats
        
    return stats

init_db()
