import pandas as pd
import sqlite3
import os
from database import DB_FILE, get_connection, init_db

def export_to_excel(file_path):
    """
    Exports all tables from the database to an Excel file with multiple styled sheets.
    """
    with get_connection() as conn:
        # Load tables to DataFrames
        df_products = pd.read_sql_query("SELECT id, name, sku, description FROM products", conn)
        df_godowns = pd.read_sql_query("SELECT id, name, location FROM godowns", conn)
        df_shops = pd.read_sql_query("SELECT id, name, location FROM shops", conn)
        
        df_gi = pd.read_sql_query("""
            SELECT g.name as Godown, p.name as Product, p.sku as SKU, gi.purchase_price as [Purchase Price], gi.mrp as MRP, gi.quantity as Quantity
            FROM godown_inventory gi
            JOIN godowns g ON gi.godown_id = g.id
            JOIN products p ON gi.product_id = p.id
        """, conn)
        
        df_si = pd.read_sql_query("""
            SELECT s.name as Shop, p.name as Product, p.sku as SKU, si.purchase_price as [Purchase Price], si.mrp as MRP, si.quantity as Quantity
            FROM shop_inventory si
            JOIN shops s ON si.shop_id = s.id
            JOIN products p ON si.product_id = p.id
        """, conn)
        
        df_workers = pd.read_sql_query("SELECT id, name, phone, salary_rate as [Salary Rate], salary_balance as [Salary Balance] FROM workers", conn)
        df_worker_txs = pd.read_sql_query("""
            SELECT w.name as Worker, wt.type as Type, wt.amount as Amount, wt.date as Date, wt.notes as Notes
            FROM worker_transactions wt
            JOIN workers w ON wt.worker_id = w.id
            ORDER BY wt.date DESC
        """, conn)
        
        df_customers = pd.read_sql_query("SELECT id, name, phone, credit_balance as [Credit Balance] FROM customers", conn)
        df_customer_txs = pd.read_sql_query("""
            SELECT c.name as Customer, ct.type as Type, ct.amount as Amount, ct.date as Date, ct.notes as Notes
            FROM customer_transactions ct
            JOIN customers c ON ct.customer_id = c.id
            ORDER BY ct.date DESC
        """, conn)
        
        df_transfers = pd.read_sql_query("""
            SELECT t.source_type as [Src Type], 
                   CASE WHEN t.source_type = 'godown' THEN (SELECT name FROM godowns WHERE id = t.source_id)
                        WHEN t.source_type = 'shop' THEN (SELECT name FROM shops WHERE id = t.source_id)
                        ELSE t.source_id END as [Source Name],
                   t.target_type as [Tgt Type],
                   CASE WHEN t.target_type = 'godown' THEN (SELECT name FROM godowns WHERE id = t.target_id)
                        WHEN t.target_type = 'shop' THEN (SELECT name FROM shops WHERE id = t.target_id)
                        WHEN t.target_type = 'customer' THEN (SELECT name FROM customers WHERE id = t.target_id)
                        ELSE t.target_id END as [Target Name],
                   p.name as Product, t.quantity as Quantity, t.date as Date, t.notes as Notes
            FROM stock_transfers t
            JOIN products p ON t.product_id = p.id
            ORDER BY t.date DESC
        """, conn)

    # Write sheets using pandas ExcelWriter
    with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
        df_products.to_excel(writer, sheet_name='Products', index=False)
        df_gi.to_excel(writer, sheet_name='Godown Inventory', index=False)
        df_si.to_excel(writer, sheet_name='Shop Inventory', index=False)
        df_transfers.to_excel(writer, sheet_name='Stock Transfers & Sales', index=False)
        df_workers.to_excel(writer, sheet_name='Workers', index=False)
        df_worker_txs.to_excel(writer, sheet_name='Worker Transactions', index=False)
        df_customers.to_excel(writer, sheet_name='Customers', index=False)
        df_customer_txs.to_excel(writer, sheet_name='Customer Transactions', index=False)
        df_godowns.to_excel(writer, sheet_name='Godowns List', index=False)
        df_shops.to_excel(writer, sheet_name='Shops List', index=False)

    # Style columns (autofit width)
    import openpyxl
    wb = openpyxl.load_workbook(file_path)
    for sheet in wb.worksheets:
        for col in sheet.columns:
            max_len = max(len(str(cell.value or '')) for cell in col)
            col_letter = openpyxl.utils.get_column_letter(col[0].column)
            sheet.column_dimensions[col_letter].width = max(max_len + 3, 10)
    wb.save(file_path)

def import_from_excel(file_path):
    """
    Imports/restores the SQLite database from an Excel sheet.
    WARNING: This resets tables and populates them from Excel.
    """
    if not os.path.exists(file_path):
        return False, "Excel file does not exist."
        
    try:
        # Check if sheets exist
        xls = pd.ExcelFile(file_path)
        required_sheets = ['Products', 'Workers', 'Customers', 'Godowns List', 'Shops List']
        for s in required_sheets:
            if s not in xls.sheet_names:
                return False, f"Missing sheet: {s} in Excel file."
                
        # Read dataframes
        df_prods = pd.read_excel(file_path, sheet_name='Products')
        df_workers = pd.read_excel(file_path, sheet_name='Workers')
        df_customers = pd.read_excel(file_path, sheet_name='Customers')
        df_godowns = pd.read_excel(file_path, sheet_name='Godowns List')
        df_shops = pd.read_excel(file_path, sheet_name='Shops List')
        
        # Read optional transactional/inventory sheets
        df_gi = pd.read_excel(file_path, sheet_name='Godown Inventory') if 'Godown Inventory' in xls.sheet_names else None
        df_si = pd.read_excel(file_path, sheet_name='Shop Inventory') if 'Shop Inventory' in xls.sheet_names else None
        
        # We delete existing SQLite database file to get a completely clean state
        if os.path.exists(DB_FILE):
            os.remove(DB_FILE)
            
        # Recreate tables
        init_db()
        
        with get_connection() as conn:
            cursor = conn.cursor()
            
            # 1. Insert products
            for _, r in df_prods.iterrows():
                cursor.execute("INSERT OR REPLACE INTO products (id, name, sku, description) VALUES (?, ?, ?, ?)",
                               (str(r.get('id', '')), str(r.get('name', '')), str(r.get('sku', '')), str(r.get('description', ''))))
                               
            # 2. Insert godowns
            for _, r in df_godowns.iterrows():
                cursor.execute("INSERT OR REPLACE INTO godowns (id, name, location) VALUES (?, ?, ?)",
                               (str(r.get('id', '')), str(r.get('name', '')), str(r.get('location', ''))))
                               
            # 3. Insert shops
            for _, r in df_shops.iterrows():
                cursor.execute("INSERT OR REPLACE INTO shops (id, name, location) VALUES (?, ?, ?)",
                               (str(r.get('id', '')), str(r.get('name', '')), str(r.get('location', ''))))
                               
            # 4. Insert workers
            for _, r in df_workers.iterrows():
                cursor.execute("INSERT OR REPLACE INTO workers (id, name, phone, salary_rate, salary_balance) VALUES (?, ?, ?, ?, ?)",
                               (str(r.get('id', '')), str(r.get('name', '')), str(r.get('phone', '')), float(r.get('Salary Rate', 0)), float(r.get('Salary Balance', 0))))
                               
            # 5. Insert customers
            for _, r in df_customers.iterrows():
                cursor.execute("INSERT OR REPLACE INTO customers (id, name, phone, credit_balance) VALUES (?, ?, ?, ?)",
                               (str(r.get('id', '')), str(r.get('name', '')), str(r.get('phone', '')), float(r.get('Credit Balance', 0))))
            
            # Map products/godowns/shops by name to fetch IDs if not matching UUID
            prod_map = {name: pid for pid, name in conn.execute("SELECT id, name FROM products").fetchall()}
            godown_map = {name: gid for gid, name in conn.execute("SELECT id, name FROM godowns").fetchall()}
            shop_map = {name: sid for sid, name in conn.execute("SELECT id, name FROM shops").fetchall()}
            
            # 6. Insert godown inventory
            if df_gi is not None:
                for _, r in df_gi.iterrows():
                    g_name = r.get('Godown')
                    p_name = r.get('Product')
                    g_id = godown_map.get(g_name)
                    p_id = prod_map.get(p_name)
                    if g_id and p_id:
                        cursor.execute("""
                            INSERT OR REPLACE INTO godown_inventory (godown_id, product_id, purchase_price, mrp, quantity)
                            VALUES (?, ?, ?, ?, ?)
                        """, (g_id, p_id, float(r.get('Purchase Price', 0)), float(r.get('MRP', 0)), int(r.get('Quantity', 0))))
                        
            # 7. Insert shop inventory
            if df_si is not None:
                for _, r in df_si.iterrows():
                    s_name = r.get('Shop')
                    p_name = r.get('Product')
                    s_id = shop_map.get(s_name)
                    p_id = prod_map.get(p_name)
                    if s_id and p_id:
                        cursor.execute("""
                            INSERT OR REPLACE INTO shop_inventory (shop_id, product_id, purchase_price, mrp, quantity)
                            VALUES (?, ?, ?, ?, ?)
                        """, (s_id, p_id, float(r.get('Purchase Price', 0)), float(r.get('MRP', 0)), int(r.get('Quantity', 0))))
                        
            # Other transaction tables can remain empty on import or optionally mapped if needed.
            # Usually we only bulk import catalog & start stock.
            conn.commit()
            
        return True, "Data imported from Excel successfully."
    except Exception as e:
        return False, f"Import failed: {str(e)}"
