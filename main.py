import sys
import os

# Redirect stdout and stderr to devnull when running under --noconsole to prevent Uvicorn logging crash
if sys.stdout is None:
    sys.stdout = open(os.devnull, "w")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w")

import uvicorn
import webbrowser
import subprocess
from fastapi import FastAPI, HTTPException, UploadFile, File, Form, Query
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional

# Import local backend modules
import database
import excel_sync
import firebase_sync

app = FastAPI(title="Tejas Masala ERP System")

# Ensure temp directory exists
os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), "temp"), exist_ok=True)

# Define request schemas
class InventoryRecord(BaseModel):
    name: str
    purchase_price: float
    mrp: float
    quantity: int
    product_type: str
    location_type: str
    location_name: str

class InventoryDelete(BaseModel):
    name: str
    product_type: str
    location_type: str
    location_name: str

class LocationPayload(BaseModel):
    type: str
    name: str
    address: Optional[str] = ""

class WorkerPayload(BaseModel):
    name: str
    phone: Optional[str] = ""
    salary_rate: float

class WorkerTxPayload(BaseModel):
    type: str
    amount: float
    notes: Optional[str] = ""

class CustomerPayload(BaseModel):
    name: str
    phone: Optional[str] = ""

class CustomerPaymentPayload(BaseModel):
    amount: float
    notes: Optional[str] = ""

class TransferPayload(BaseModel):
    source_type: str
    source_name: str
    target_type: str
    target_name: str
    product_name: str
    product_type: str
    quantity: int

class SalePayload(BaseModel):
    source_type: str
    source_name: str
    customer_id: str
    product_name: str
    product_type: str
    quantity: int
    sell_price: float
    is_credit: bool

class SettlementPayload(BaseModel):
    source_type: str
    source_name: str
    product_name: str
    product_type: str
    quantity: int
    notes: Optional[str] = ""

# ==========================================
# API Routes
# ==========================================

# Dashboard Stats
@app.get("/api/stats")
def get_stats():
    try:
        return database.get_dashboard_stats()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Recent Activity Log (Transfers / Sales)
@app.get("/api/recent-transfers")
def get_recent_transfers():
    try:
        with database.get_connection() as conn:
            query = """
                SELECT date, source_type, source_name, target_type, target_name, product_name, product_type, quantity, notes
                FROM stock_transfers
                ORDER BY date DESC LIMIT 8
            """
            rows = conn.execute(query).fetchall()
        return [dict(r) for r in rows]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Inventory CRUD
@app.get("/api/inventory")
def get_inventory_records():
    try:
        rows = database.get_inventory()
        return [dict(r) for r in rows]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/inventory")
def add_update_inventory(record: InventoryRecord):
    try:
        database.update_inventory(
            record.name,
            record.purchase_price,
            record.mrp,
            record.quantity,
            record.product_type,
            record.location_type,
            record.location_name
        )
        return {"status": "success", "message": "Inventory record saved successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/inventory")
def delete_inventory(record: InventoryDelete):
    try:
        database.delete_inventory_item(
            record.name,
            record.product_type,
            record.location_type,
            record.location_name
        )
        return {"status": "success", "message": "Inventory record deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Location CRUD
@app.get("/api/locations")
def get_locations():
    try:
        rows = database.get_locations()
        return [dict(r) for r in rows]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/locations")
def create_location(loc: LocationPayload):
    try:
        lid = database.add_location(loc.type, loc.name, loc.address)
        if lid:
            return {"status": "success", "id": lid}
        else:
            raise HTTPException(status_code=400, detail="Location name already exists!")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.put("/api/locations/{loc_id}")
def edit_location(loc_id: str, loc: LocationPayload):
    try:
        success = database.update_location(loc_id, loc.type, loc.name, loc.address)
        if success:
            return {"status": "success"}
        else:
            raise HTTPException(status_code=400, detail="Failed to update. Make sure the name is unique.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/locations/{loc_id}")
def remove_location(loc_id: str):
    try:
        database.delete_location(loc_id)
        return {"status": "success"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Workers Salary CRUD
@app.get("/api/workers")
def get_workers():
    try:
        rows = database.get_workers()
        return [dict(r) for r in rows]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/workers")
def create_worker(worker: WorkerPayload):
    try:
        wid = database.add_worker(worker.name, worker.phone, worker.salary_rate)
        if wid:
            return {"status": "success", "id": wid}
        else:
            raise HTTPException(status_code=400, detail="Worker name already exists!")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/workers/{worker_id}/transactions")
def get_worker_txs(worker_id: str):
    try:
        rows = database.get_worker_transactions(worker_id)
        return [dict(r) for r in rows]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/workers/{worker_id}/transactions")
def record_worker_tx(worker_id: str, tx: WorkerTxPayload):
    try:
        success, msg = database.record_worker_transaction(worker_id, tx.type, tx.amount, tx.notes)
        if success:
            return {"status": "success", "message": msg}
        else:
            raise HTTPException(status_code=400, detail=msg)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Customers CRUD
@app.get("/api/customers")
def get_customers():
    try:
        rows = database.get_customers()
        return [dict(r) for r in rows]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/customers")
def create_customer(c: CustomerPayload):
    try:
        cid = database.add_customer(c.name, c.phone)
        if cid:
            return {"status": "success", "id": cid}
        else:
            raise HTTPException(status_code=400, detail="Customer name already exists!")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/customers/{customer_id}/transactions")
def get_customer_txs(customer_id: str):
    try:
        rows = database.get_customer_transactions(customer_id)
        return [dict(r) for r in rows]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/customers/{customer_id}/payments")
def record_customer_payment(customer_id: str, payment: CustomerPaymentPayload):
    try:
        success, msg = database.record_customer_payment(customer_id, payment.amount, payment.notes)
        if success:
            return {"status": "success", "message": msg}
        else:
            raise HTTPException(status_code=400, detail=msg)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Sync & Backup APIs
@app.get("/api/sync/excel/export")
def export_excel():
    try:
        temp_file_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "temp", "tejas_inventory_export.xlsx")
        excel_sync.export_to_excel(temp_file_path)
        return FileResponse(
            temp_file_path,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            filename="tejas_inventory.xlsx"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/sync/excel/import")
async def import_excel(file: UploadFile = File(...)):
    try:
        temp_file_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "temp", "tejas_inventory_import.xlsx")
        with open(temp_file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
            
        success, msg = excel_sync.import_from_excel(temp_file_path)
        
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)
            
        if success:
            return {"status": "success", "message": msg}
        else:
            raise HTTPException(status_code=400, detail=msg)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/sync/firebase/config")
def get_firebase_config():
    config = firebase_sync.load_firebase_config()
    if config:
        return {
            "cred_path": os.path.basename(config.get("cred_path", "")),
            "db_url": config.get("db_url", "")
        }
    return {"cred_path": "", "db_url": ""}

@app.post("/api/sync/firebase/config")
async def save_firebase_config(db_url: str = Form(...), file: UploadFile = File(None)):
    try:
        cred_path = ""
        config = firebase_sync.load_firebase_config()
        if config:
            cred_path = config.get("cred_path", "")
            
        if file:
            from database import get_persistent_path
            dest_path = get_persistent_path("firebase_credentials.json")
            with open(dest_path, "wb") as buffer:
                content = await file.read()
                buffer.write(content)
            cred_path = dest_path
            
        firebase_sync.save_firebase_config(cred_path, db_url)

        # Check if local database is empty, if so auto-load from Firebase
        db_empty = False
        try:
            with database.get_connection() as conn:
                row = conn.execute("SELECT COUNT(*) as count FROM inventory").fetchone()
                if row and row["count"] == 0:
                    db_empty = True
        except Exception:
            db_empty = True

        if db_empty:
            restored, msg = firebase_sync.restore_from_firebase()
            if restored:
                return {"status": "success", "message": "Firebase config saved. Local database was empty, so data has been successfully synced and loaded from Firebase!"}
            else:
                return {"status": "success", "message": f"Firebase config saved, but auto-sync failed: {msg}"}

        return {"status": "success", "message": "Firebase configuration saved successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/sync/firebase/test")
def test_firebase():
    success, msg = firebase_sync.test_firebase_connection()
    if success:
        return {"status": "success", "message": msg}
    else:
        raise HTTPException(status_code=400, detail=msg)

@app.post("/api/sync/firebase/backup")
def cloud_backup():
    success, msg = firebase_sync.backup_to_firebase()
    if success:
        return {"status": "success", "message": msg}
    else:
        raise HTTPException(status_code=400, detail=msg)

@app.post("/api/sync/firebase/restore")
def cloud_restore():
    success, msg = firebase_sync.restore_from_firebase()
    if success:
        return {"status": "success", "message": msg}
    else:
        raise HTTPException(status_code=400, detail=msg)

# Logs Retrieval
@app.get("/api/logs")
def get_activity_logs():
    try:
        rows = database.get_system_logs()
        return [dict(r) for r in rows]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Helpers for Dropdowns / Forms
@app.get("/api/location-names/{loc_type}")
def get_location_names_by_type(loc_type: str):
    try:
        return database.get_location_names(loc_type)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/product-names")
def get_unique_product_names():
    try:
        return database.get_product_names()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/product-types/{prod_name}")
def get_product_types_by_name(prod_name: str):
    try:
        return database.get_product_types(prod_name)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/query-stock")
def get_stock_level(
    name: str = Query(...), 
    product_type: str = Query(""), 
    location_type: str = Query(...), 
    location_name: str = Query(...)
):
    try:
        with database.get_connection() as conn:
            row = conn.execute("""
                SELECT quantity, mrp FROM inventory 
                WHERE name = ? AND product_type = ? AND location_type = ? AND location_name = ?
            """, (name, product_type, location_type, location_name)).fetchone()
        if row:
            return {"quantity": row["quantity"], "mrp": row["mrp"]}
        else:
            return {"quantity": 0, "mrp": 0.0}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Operations Submissions
@app.post("/api/transfers")
def transfer_stock_record(payload: TransferPayload):
    try:
        success, msg = database.transfer_stock(
            payload.source_type,
            payload.source_name,
            payload.target_type,
            payload.target_name,
            payload.product_name,
            payload.product_type,
            payload.quantity
        )
        if success:
            return {"status": "success", "message": msg}
        else:
            raise HTTPException(status_code=400, detail=msg)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/sales")
def log_sale_record(payload: SalePayload):
    try:
        success, msg = database.record_sale(
            payload.source_type,
            payload.source_name,
            payload.customer_id,
            payload.product_name,
            payload.product_type,
            payload.quantity,
            payload.sell_price,
            payload.is_credit,
            notes=f"Sold at Rs. {payload.sell_price}/item/kg"
        )
        if success:
            return {"status": "success", "message": msg}
        else:
            raise HTTPException(status_code=400, detail=msg)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/settlement")
def log_settlement_record(payload: SettlementPayload):
    try:
        success, msg = database.record_settlement(
            payload.source_type,
            payload.source_name,
            payload.product_name,
            payload.product_type,
            payload.quantity,
            payload.notes
        )
        if success:
            return {"status": "success", "message": msg}
        else:
            raise HTTPException(status_code=400, detail=msg)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/settlements")
def get_settlements():
    try:
        with database.get_connection() as conn:
            query = """
                SELECT date, source_type, source_name, product_name, product_type, quantity, notes
                FROM stock_transfers
                WHERE target_type = 'settlement'
                ORDER BY date DESC
            """
            rows = conn.execute(query).fetchall()
        return [dict(r) for r in rows]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Serve SPA Static files
def get_static_path():
    import sys
    if getattr(sys, 'frozen', False):
        return os.path.join(sys._MEIPASS, "static")
    else:
        return os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")

app.mount("/", StaticFiles(directory=get_static_path(), html=True), name="static")

def launch_browser(url):
    import platform
    current_os = platform.system()
    
    if current_os == "Windows":
        # Try to find Chrome
        chrome_paths = [
            os.path.expandvars(r"%ProgramFiles%\Google\Chrome\Application\chrome.exe"),
            os.path.expandvars(r"%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"),
            os.path.expandvars(r"%LocalAppData%\Google\Chrome\Application\chrome.exe"),
        ]
        for path in chrome_paths:
            if os.path.exists(path):
                try:
                    subprocess.Popen([path, url, "--disable-print-preview"])
                    return
                except Exception:
                    pass

        # Try to find Edge
        edge_paths = [
            os.path.expandvars(r"%ProgramFiles%\Microsoft\Edge\Application\msedge.exe"),
            os.path.expandvars(r"%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe"),
        ]
        for path in edge_paths:
            if os.path.exists(path):
                try:
                    subprocess.Popen([path, url, "--disable-features=PrintPreview"])
                    return
                except Exception:
                    pass
    elif current_os == "Darwin":  # macOS
        # Try to launch Google Chrome with print-preview disabled
        try:
            subprocess.Popen(["open", "-a", "Google Chrome", url, "--args", "--disable-print-preview"])
            return
        except Exception:
            pass

    # Fallback to default browser
    try:
        webbrowser.open(url)
    except Exception:
        pass

if __name__ == "__main__":
    # Free port 8000 if it is already in use by another process
    try:
        import platform
        current_os = platform.system()
        if current_os == "Windows":
            # Search for process ID listening on port 8000
            netstat_cmd = "netstat -aon | findstr :8000 | findstr LISTENING"
            output = subprocess.check_output(netstat_cmd, shell=True).decode()
            for line in output.strip().split("\n"):
                parts = line.strip().split()
                if len(parts) >= 5:
                    pid = parts[-1]
                    subprocess.run(f"taskkill /f /pid {pid}", shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        else:  # macOS or Linux
            # Find and kill process using port 8000
            pid_bytes = subprocess.check_output(["lsof", "-t", "-i:8000"])
            pids = pid_bytes.decode().strip().split("\n")
            for pid in pids:
                if pid:
                    subprocess.run(["kill", "-9", pid], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass

    # Launch browser automatically without print preview
    launch_browser("http://127.0.0.1:8000")
    
    # Run uvicorn server
    uvicorn.run(app, host="127.0.0.1", port=8000)
