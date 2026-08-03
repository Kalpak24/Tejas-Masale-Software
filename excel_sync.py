import pandas as pd
import sqlite3
import os
import uuid
import database
from database import DB_FILE, get_connection, init_db

def export_to_excel(file_path):
    """
    Exports the SQLite database to an Excel sheet.
    Inventory is exported in the requested schema: name | P - price | MRP | Quantity | type | location type | location name
    """
    with get_connection() as conn:
        # 1. Locations Table
        df_locations = pd.read_sql_query("SELECT id, type, name, address FROM locations", conn)
        
        # 2. Unified Inventory Table
        df_inventory = pd.read_sql_query("""
            SELECT name, 
                   purchase_price as [P - price], 
                   mrp as [MRP], 
                   quantity as [Quantity], 
                   product_type as [type], 
                   location_type as [location type],
                   location_name as [location name]
            FROM inventory
        """, conn)
        
        # 3. Other details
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
            SELECT source_type as [Src Type], source_name as [Source Location],
                   target_type as [Tgt Type], target_name as [Target / Customer],
                   product_name as [Product], product_type as [Prod Type],
                   quantity as [Quantity], date as [Date], notes as [Notes]
            FROM stock_transfers
            ORDER BY date DESC
        """, conn)
        
        # 4. System Logs Table
        df_logs = pd.read_sql_query("""
            SELECT timestamp as [Timestamp], category as [Category], action as [Action], details as [Details], operator as [Operator]
            FROM system_logs
            ORDER BY timestamp DESC
        """, conn)

    with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
        df_locations.to_excel(writer, sheet_name='Locations', index=False)
        df_inventory.to_excel(writer, sheet_name='Inventory', index=False)
        df_transfers.to_excel(writer, sheet_name='Stock Transfers & Sales', index=False)
        df_workers.to_excel(writer, sheet_name='Workers', index=False)
        df_worker_txs.to_excel(writer, sheet_name='Worker Transactions', index=False)
        df_customers.to_excel(writer, sheet_name='Customers', index=False)
        df_customer_txs.to_excel(writer, sheet_name='Customer Transactions', index=False)
        df_logs.to_excel(writer, sheet_name='System Logs', index=False)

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
    Imports all details from Excel, supporting the locations and inventory format.
    """
    if not os.path.exists(file_path):
        return False, "Excel file does not exist."
        
    try:
        xls = pd.ExcelFile(file_path)
        if 'Inventory' not in xls.sheet_names:
            return False, "Missing 'Inventory' sheet in Excel workbook."
            
        df_locs = pd.read_excel(file_path, sheet_name='Locations') if 'Locations' in xls.sheet_names else None
        df_inv = pd.read_excel(file_path, sheet_name='Inventory')
        
        df_workers = pd.read_excel(file_path, sheet_name='Workers') if 'Workers' in xls.sheet_names else None
        df_customers = pd.read_excel(file_path, sheet_name='Customers') if 'Customers' in xls.sheet_names else None
        df_logs = pd.read_excel(file_path, sheet_name='System Logs') if 'System Logs' in xls.sheet_names else None
        
        # Reset local DB contents safely (no file deletion to prevent Windows file locks)
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("PRAGMA foreign_keys = OFF;")
            cursor.execute("DELETE FROM inventory;")
            cursor.execute("DELETE FROM locations;")
            cursor.execute("DELETE FROM workers;")
            cursor.execute("DELETE FROM worker_transactions;")
            cursor.execute("DELETE FROM customers;")
            cursor.execute("DELETE FROM customer_transactions;")
            cursor.execute("DELETE FROM stock_transfers;")
            cursor.execute("DELETE FROM system_logs;")
            cursor.execute("PRAGMA foreign_keys = ON;")
            conn.commit()
        
        with get_connection() as conn:
            cursor = conn.cursor()
            
            # Load Locations
            if df_locs is not None:
                for _, r in df_locs.iterrows():
                    cursor.execute("""
                        INSERT OR REPLACE INTO locations (id, type, name, address)
                        VALUES (?, ?, ?, ?)
                    """, (
                        str(r.get('id', uuid.uuid4().hex)),
                        str(r.get('type', '')),
                        str(r.get('name', '')),
                        str(r.get('address', ''))
                    ))
            
            # Load Inventory
            for _, r in df_inv.iterrows():
                cursor.execute("""
                    INSERT OR REPLACE INTO inventory (name, purchase_price, mrp, quantity, product_type, location_type, location_name)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    str(r.get('name', '')),
                    float(r.get('P - price', 0.0)),
                    float(r.get('MRP', 0.0)),
                    int(r.get('Quantity', 0)),
                    str(r.get('type', '')),
                    str(r.get('location type', '')),
                    str(r.get('location name', ''))
                ))
                
            # Load Workers
            if df_workers is not None:
                for _, r in df_workers.iterrows():
                    cursor.execute("""
                        INSERT OR REPLACE INTO workers (id, name, phone, salary_rate, salary_balance)
                        VALUES (?, ?, ?, ?, ?)
                    """, (
                        str(r.get('id', uuid.uuid4().hex)),
                        str(r.get('name', '')),
                        str(r.get('phone', '')),
                        float(r.get('Salary Rate', 0.0)),
                        float(r.get('Salary Balance', 0.0))
                    ))
                    
            # Load Customers
            if df_customers is not None:
                for _, r in df_customers.iterrows():
                    cursor.execute("""
                        INSERT OR REPLACE INTO customers (id, name, phone, credit_balance)
                        VALUES (?, ?, ?, ?)
                    """, (
                        str(r.get('id', uuid.uuid4().hex)),
                        str(r.get('name', '')),
                        str(r.get('phone', '')),
                        float(r.get('Credit Balance', 0.0))
                    ))
                    
            # Load Logs
            if df_logs is not None:
                for _, r in df_logs.iterrows():
                    cursor.execute("""
                        INSERT OR REPLACE INTO system_logs (id, timestamp, category, action, details, operator)
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (
                        uuid.uuid4().hex,
                        str(r.get('Timestamp', '')),
                        str(r.get('Category', '')),
                        str(r.get('Action', '')),
                        str(r.get('Details', '')),
                        str(r.get('Operator', 'System'))
                    ))
                    
            conn.commit()
            
        database.log_activity("SYNC", "Import from Excel", "Imported databases and system audit logs from spreadsheet backup.")
        return True, "Inventory and database successfully imported from Excel."
    except Exception as e:
        return False, f"Import failed: {str(e)}"
