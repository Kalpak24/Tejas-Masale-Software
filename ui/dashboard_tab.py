from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget, 
                             QTableWidgetItem, QHeaderView, QLineEdit, QPushButton, QMessageBox)
from PySide6.QtCore import Qt, QTimer
import database

class DashboardTab(QWidget):
    def __init__(self):
        super().__init__()
        self.is_unlocked = False
        self.remaining_seconds = 0
        
        # Setup Timer for countdown and re-locking
        self.timer = QTimer()
        self.timer.timeout.connect(self.timer_tick)
        
        self.init_ui()
        self.refresh_data()
        
    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # Header Row
        header_layout = QHBoxLayout()
        header = QLabel("Dashboard")
        header.setStyleSheet("font-size: 24px; font-weight: bold; color: #f8fafc;")
        header_layout.addWidget(header)
        
        # Lock status indicator and controls
        header_layout.addStretch()
        
        self.lbl_lock_status = QLabel("🔒 Locked")
        self.lbl_lock_status.setStyleSheet("color: #ef4444; font-weight: bold; font-size: 13px; margin-right: 10px;")
        header_layout.addWidget(self.lbl_lock_status)
        
        self.txt_pass = QLineEdit()
        self.txt_pass.setEchoMode(QLineEdit.Password)
        self.txt_pass.setPlaceholderText("Enter Password")
        self.txt_pass.setFixedWidth(130)
        self.txt_pass.returnPressed.connect(self.check_unlock)
        header_layout.addWidget(self.txt_pass)
        
        self.btn_unlock = QPushButton("Unlock")
        self.btn_unlock.setObjectName("PrimaryButton")
        self.btn_unlock.setFixedWidth(80)
        self.btn_unlock.clicked.connect(self.check_unlock)
        header_layout.addWidget(self.btn_unlock)
        
        # Manual Lock Button (Hidden when locked)
        self.btn_lock = QPushButton("Lock Now")
        self.btn_lock.setObjectName("DangerButton")
        self.btn_lock.setFixedWidth(90)
        self.btn_lock.clicked.connect(self.lock_data)
        self.btn_lock.setVisible(False)
        header_layout.addWidget(self.btn_lock)
        
        layout.addLayout(header_layout)
        
        # Stats Grid (Row 1)
        row1_layout = QHBoxLayout()
        row1_layout.setSpacing(15)
        
        self.card_stock_val = self.create_stat_card("Stock Valuation", "Rs. *****", "Godown: Rs. ***** | Shop: Rs. *****")
        self.card_sales = self.create_stat_card("Total Sales Revenue", "Rs. *****", "***** sales | ***** items sold")
        self.card_cust_credit = self.create_stat_card("Customer Credit Balance", "Rs. *****", "Outstanding customer debts")
        
        row1_layout.addWidget(self.card_stock_val)
        row1_layout.addWidget(self.card_sales)
        row1_layout.addWidget(self.card_cust_credit)
        layout.addLayout(row1_layout)
        
        # Stats Grid (Row 2)
        row2_layout = QHBoxLayout()
        row2_layout.setSpacing(15)
        
        self.card_worker_salary = self.create_stat_card("Worker Salary Owed", "Rs. *****", "Total unpaid wages")
        self.card_worker_credit = self.create_stat_card("Worker Credit Given", "Rs. *****", "Advances outstanding")
        
        # Add a dummy spacer or placeholder to balance Row 2
        placeholder = QWidget()
        placeholder.setStyleSheet("background-color: transparent;")
        
        row2_layout.addWidget(self.card_worker_salary)
        row2_layout.addWidget(self.card_worker_credit)
        row2_layout.addWidget(placeholder)
        layout.addLayout(row2_layout)
        
        # Recent Activities Header
        activities_header = QLabel("Recent Stock Transfers & Sales")
        activities_header.setStyleSheet("font-size: 18px; font-weight: bold; color: #f8fafc; margin-top: 10px;")
        layout.addWidget(activities_header)
        
        # Recent Activities Table
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["Date", "Type", "Source Location", "Target / Customer", "Product", "Qty"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setStyleSheet("background-color: #1e293b; border: 1px solid #334155; border-radius: 8px;")
        layout.addWidget(self.table)
        
        self.setLayout(layout)
        
    def create_stat_card(self, title, value, subtext):
        card = QWidget()
        card.setObjectName("StatCard")
        card.setStyleSheet("""
            QWidget#StatCard {
                background-color: #1e293b;
                border: 1px solid #334155;
                border-radius: 12px;
            }
        """)
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(15, 15, 15, 15)
        
        lbl_title = QLabel(title)
        lbl_title.setObjectName("StatTitle")
        lbl_title.setStyleSheet("font-size: 11px; font-weight: bold; color: #94a3b8; text-transform: uppercase;")
        
        lbl_value = QLabel(value)
        lbl_value.setObjectName("StatValue")
        lbl_value.setStyleSheet("font-size: 24px; font-weight: bold; color: #f97316; margin: 5px 0px;")
        
        lbl_sub = QLabel(subtext)
        lbl_sub.setStyleSheet("font-size: 12px; color: #64748b;")
        
        card_layout.addWidget(lbl_title)
        card_layout.addWidget(lbl_value)
        card_layout.addWidget(lbl_sub)
        
        # Store label references to update them later
        card.lbl_value = lbl_value
        card.lbl_sub = lbl_sub
        
        return card

    def check_unlock(self):
        password = self.txt_pass.text()
        # Default security PIN: '1234'
        if password == "1234":
            self.is_unlocked = True
            self.remaining_seconds = 120
            
            # Toggle controls visibility
            self.txt_pass.setVisible(False)
            self.btn_unlock.setVisible(False)
            self.btn_lock.setVisible(True)
            
            # Update Lock status & start countdown
            self.lbl_lock_status.setText("🔓 Unlocked (120s)")
            self.lbl_lock_status.setStyleSheet("color: #10b981; font-weight: bold; font-size: 13px; margin-right: 10px;")
            self.timer.start(1000)
            
            self.txt_pass.clear()
            self.refresh_data()
        else:
            QMessageBox.warning(self, "Access Denied", "Incorrect password! Try '1234'.")
            self.txt_pass.clear()

    def timer_tick(self):
        self.remaining_seconds -= 1
        if self.remaining_seconds <= 0:
            self.lock_data()
        else:
            self.lbl_lock_status.setText(f"🔓 Unlocked ({self.remaining_seconds}s)")

    def lock_data(self):
        self.is_unlocked = False
        self.timer.stop()
        
        # Toggle controls visibility
        self.txt_pass.setVisible(True)
        self.btn_unlock.setVisible(True)
        self.btn_lock.setVisible(False)
        
        self.lbl_lock_status.setText("🔒 Locked")
        self.lbl_lock_status.setStyleSheet("color: #ef4444; font-weight: bold; font-size: 13px; margin-right: 10px;")
        
        self.refresh_data()

    def refresh_data(self):
        # Fetch stats from DB
        stats = database.get_dashboard_stats()
        
        # Update cards based on lock state
        if self.is_unlocked:
            self.card_stock_val.lbl_value.setText(f"Rs. {stats['godown_val'] + stats['shop_val']:,.2f}")
            self.card_stock_val.lbl_sub.setText(f"Godowns: Rs. {stats['godown_val']:,.2f} | Shops: Rs. {stats['shop_val']:,.2f}")
            
            self.card_sales.lbl_value.setText(f"Rs. {stats['sales_revenue']:,.2f}")
            self.card_sales.lbl_sub.setText(f"{stats['sales_count']} sales | {stats['items_sold']} items sold")
            
            self.card_cust_credit.lbl_value.setText(f"Rs. {stats['customer_credit']:,.2f}")
            
            self.card_worker_salary.lbl_value.setText(f"Rs. {stats['worker_owed']:,.2f}")
            self.card_worker_credit.lbl_value.setText(f"Rs. {stats['worker_advance']:,.2f}")
        else:
            self.card_stock_val.lbl_value.setText("Rs. *****")
            self.card_stock_val.lbl_sub.setText("Godowns: Rs. ***** | Shops: Rs. *****")
            
            self.card_sales.lbl_value.setText("Rs. *****")
            self.card_sales.lbl_sub.setText("***** sales | ***** items sold")
            
            self.card_cust_credit.lbl_value.setText("Rs. *****")
            
            self.card_worker_salary.lbl_value.setText("Rs. *****")
            self.card_worker_credit.lbl_value.setText("Rs. *****")
        
        # Load recent transfers into table
        with database.get_connection() as conn:
            query = """
                SELECT t.date, t.source_type, 
                       CASE WHEN t.source_type = 'godown' THEN (SELECT name FROM godowns WHERE id = t.source_id)
                            WHEN t.source_type = 'shop' THEN (SELECT name FROM shops WHERE id = t.source_id)
                            ELSE t.source_id END as source_name,
                       t.target_type,
                       CASE WHEN t.target_type = 'godown' THEN (SELECT name FROM godowns WHERE id = t.target_id)
                            WHEN t.target_type = 'shop' THEN (SELECT name FROM shops WHERE id = t.target_id)
                            WHEN t.target_type = 'customer' THEN (SELECT name FROM customers WHERE id = t.target_id)
                            ELSE t.target_id END as target_name,
                       p.name as product_name, t.quantity
                FROM stock_transfers t
                JOIN products p ON t.product_id = p.id
                ORDER BY t.date DESC LIMIT 8
            """
            rows = conn.execute(query).fetchall()
            
        self.table.setRowCount(0)
        for i, row in enumerate(rows):
            self.table.insertRow(i)
            
            # Map type nicely
            tx_type = "Transfer"
            if row['target_type'] == 'customer':
                tx_type = "Sale (Credit)"
                
            qty_text = str(row['quantity']) if self.is_unlocked else "***"
            
            self.table.setItem(i, 0, QTableWidgetItem(str(row['date'])))
            self.table.setItem(i, 1, QTableWidgetItem(tx_type))
            self.table.setItem(i, 2, QTableWidgetItem(str(row['source_name'] or 'N/A')))
            self.table.setItem(i, 3, QTableWidgetItem(str(row['target_name'] or 'N/A')))
            self.table.setItem(i, 4, QTableWidgetItem(str(row['product_name'])))
            self.table.setItem(i, 5, QTableWidgetItem(qty_text))
            
            # Make items read-only
            for col in range(6):
                self.table.item(i, col).setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)
