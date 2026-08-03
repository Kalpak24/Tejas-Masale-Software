from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, 
                             QPushButton, QSpinBox, QDoubleSpinBox, QCheckBox, QMessageBox, 
                             QGroupBox, QFormLayout)
from PySide6.QtCore import Qt
import database

class TransferTab(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.load_dropdowns()
        
    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # Header
        header = QLabel("Operations: Stock Transfer & Sales")
        header.setStyleSheet("font-size: 24px; font-weight: bold; color: #f8fafc;")
        layout.addWidget(header)
        
        # Split into two panels side-by-side
        panels_layout = QHBoxLayout()
        panels_layout.setSpacing(20)
        
        # Left Panel: Godown to Shop Transfer
        grp_transfer = QGroupBox("Stock Transfer (Godown to Shop)")
        grp_transfer.setStyleSheet("""
            QGroupBox {
                background-color: #1e293b;
                border: 1px solid #334155;
                border-radius: 10px;
                margin-top: 15px;
                padding-top: 20px;
                font-weight: bold;
                color: #f97316;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top left;
                padding: 0 10px;
            }
        """)
        trans_form = QFormLayout(grp_transfer)
        trans_form.setSpacing(15)
        
        self.combo_trans_godown = QComboBox()
        self.combo_trans_shop = QComboBox()
        self.combo_trans_product = QComboBox()
        
        self.lbl_godown_stock = QLabel("Available Stock: -")
        self.lbl_godown_stock.setStyleSheet("color: #94a3b8; font-style: italic;")
        
        self.num_trans_qty = QSpinBox()
        self.num_trans_qty.setRange(1, 100000)
        
        # Connections to update stock label
        self.combo_trans_godown.currentIndexChanged.connect(self.update_godown_stock_label)
        self.combo_trans_product.currentIndexChanged.connect(self.update_godown_stock_label)
        
        trans_form.addRow("Source Godown:", self.combo_trans_godown)
        trans_form.addRow("Target Shop:", self.combo_trans_shop)
        trans_form.addRow("Product:", self.combo_trans_product)
        trans_form.addRow("", self.lbl_godown_stock)
        trans_form.addRow("Quantity to Transfer:", self.num_trans_qty)
        
        btn_do_transfer = QPushButton("Transfer Stock")
        btn_do_transfer.setObjectName("PrimaryButton")
        btn_do_transfer.clicked.connect(self.execute_transfer)
        trans_form.addRow("", btn_do_transfer)
        
        # Right Panel: Shop to Customer Sale
        grp_sale = QGroupBox("Shop Sales (Shop to Customer)")
        grp_sale.setStyleSheet("""
            QGroupBox {
                background-color: #1e293b;
                border: 1px solid #334155;
                border-radius: 10px;
                margin-top: 15px;
                padding-top: 20px;
                font-weight: bold;
                color: #f97316;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top left;
                padding: 0 10px;
            }
        """)
        sale_form = QFormLayout(grp_sale)
        sale_form.setSpacing(15)
        
        self.combo_sale_shop = QComboBox()
        self.combo_sale_customer = QComboBox()
        self.combo_sale_product = QComboBox()
        
        self.lbl_shop_stock = QLabel("Available Stock: - | MRP: -")
        self.lbl_shop_stock.setStyleSheet("color: #94a3b8; font-style: italic;")
        
        self.num_sale_qty = QSpinBox()
        self.num_sale_qty.setRange(1, 100000)
        
        self.num_sale_price = QDoubleSpinBox()
        self.num_sale_price.setRange(0, 100000)
        self.num_sale_price.setSingleStep(5)
        
        self.chk_credit = QCheckBox("Record on Customer Credit")
        self.chk_credit.setChecked(True)
        
        # Connections
        self.combo_sale_shop.currentIndexChanged.connect(self.update_shop_stock_label)
        self.combo_sale_product.currentIndexChanged.connect(self.update_shop_stock_label)
        
        sale_form.addRow("Source Shop:", self.combo_sale_shop)
        sale_form.addRow("Customer:", self.combo_sale_customer)
        sale_form.addRow("Product:", self.combo_sale_product)
        sale_form.addRow("", self.lbl_shop_stock)
        sale_form.addRow("Quantity:", self.num_sale_qty)
        sale_form.addRow("Selling Price (per item):", self.num_sale_price)
        sale_form.addRow("", self.chk_credit)
        
        btn_do_sale = QPushButton("Record Sale")
        btn_do_sale.setObjectName("PrimaryButton")
        btn_do_sale.clicked.connect(self.execute_sale)
        sale_form.addRow("", btn_do_sale)
        
        panels_layout.addWidget(grp_transfer)
        panels_layout.addWidget(grp_sale)
        layout.addLayout(panels_layout)
        
        # Refresh trigger button
        btn_refresh_all = QPushButton("Reload Options & Stock Values")
        btn_refresh_all.clicked.connect(self.load_dropdowns)
        layout.addWidget(btn_refresh_all)
        
        self.setLayout(layout)
        
    def load_dropdowns(self):
        # Disable signals
        self.combo_trans_godown.blockSignals(True)
        self.combo_trans_shop.blockSignals(True)
        self.combo_trans_product.blockSignals(True)
        self.combo_sale_shop.blockSignals(True)
        self.combo_sale_customer.blockSignals(True)
        self.combo_sale_product.blockSignals(True)
        
        # Clear items
        self.combo_trans_godown.clear()
        self.combo_trans_shop.clear()
        self.combo_trans_product.clear()
        self.combo_sale_shop.clear()
        self.combo_sale_customer.clear()
        self.combo_sale_product.clear()
        
        # Load Godowns
        godowns = database.get_godowns()
        for g in godowns:
            self.combo_trans_godown.addItem(g['name'], g['id'])
            
        # Load Shops
        shops = database.get_shops()
        for s in shops:
            self.combo_trans_shop.addItem(s['name'], s['id'])
            self.combo_sale_shop.addItem(s['name'], s['id'])
            
        # Load Products
        products = database.get_products()
        for p in products:
            self.combo_trans_product.addItem(p['name'], p['id'])
            self.combo_sale_product.addItem(p['name'], p['id'])
            
        # Load Customers
        customers = database.get_customers()
        for c in customers:
            self.combo_sale_customer.addItem(c['name'], c['id'])
            
        # Re-enable signals
        self.combo_trans_godown.blockSignals(False)
        self.combo_trans_shop.blockSignals(False)
        self.combo_trans_product.blockSignals(False)
        self.combo_sale_shop.blockSignals(False)
        self.combo_sale_customer.blockSignals(False)
        self.combo_sale_product.blockSignals(False)
        
        # Trigger updates
        self.update_godown_stock_label()
        self.update_shop_stock_label()
        
    def update_godown_stock_label(self):
        godown_id = self.combo_trans_godown.currentData()
        prod_id = self.combo_trans_product.currentData()
        if not godown_id or not prod_id:
            self.lbl_godown_stock.setText("Available Stock: -")
            return
            
        with database.get_connection() as conn:
            row = conn.execute("""
                SELECT quantity FROM godown_inventory 
                WHERE godown_id = ? AND product_id = ?
            """, (godown_id, prod_id)).fetchone()
            
        qty = row['quantity'] if row else 0
        self.lbl_godown_stock.setText(f"Available Stock: {qty} items")
        self.num_trans_qty.setMaximum(max(qty, 1))

    def update_shop_stock_label(self):
        shop_id = self.combo_sale_shop.currentData()
        prod_id = self.combo_sale_product.currentData()
        if not shop_id or not prod_id:
            self.lbl_shop_stock.setText("Available Stock: - | MRP: -")
            return
            
        with database.get_connection() as conn:
            row = conn.execute("""
                SELECT quantity, mrp FROM shop_inventory 
                WHERE shop_id = ? AND product_id = ?
            """, (shop_id, prod_id)).fetchone()
            
        qty = row['quantity'] if row else 0
        mrp = row['mrp'] if row else 0.0
        
        self.lbl_shop_stock.setText(f"Available Stock: {qty} items | MRP: Rs. {mrp:.2f}")
        self.num_sale_qty.setMaximum(max(qty, 1))
        self.num_sale_price.setValue(mrp)
        
    def execute_transfer(self):
        source_id = self.combo_trans_godown.currentData()
        target_id = self.combo_trans_shop.currentData()
        product_id = self.combo_trans_product.currentData()
        qty = self.num_trans_qty.value()
        
        if not source_id or not target_id or not product_id:
            QMessageBox.warning(self, "Warning", "Please select valid Source, Target, and Product.")
            return
            
        success, msg = database.transfer_stock("godown", source_id, "shop", target_id, product_id, qty)
        if success:
            QMessageBox.information(self, "Success", msg)
            self.update_godown_stock_label()
            self.update_shop_stock_label()
        else:
            QMessageBox.warning(self, "Error", msg)

    def execute_sale(self):
        shop_id = self.combo_sale_shop.currentData()
        customer_id = self.combo_sale_customer.currentData()
        product_id = self.combo_sale_product.currentData()
        qty = self.num_sale_qty.value()
        price = self.num_sale_price.value()
        is_credit = self.chk_credit.isChecked()
        
        if not shop_id or not customer_id or not product_id:
            QMessageBox.warning(self, "Warning", "Please select valid Shop, Customer, and Product.")
            return
            
        success, msg = database.record_sale(
            shop_id, customer_id, product_id, qty, price, is_credit, 
            notes=f"Sold at Rs. {price}/item"
        )
        if success:
            QMessageBox.information(self, "Success", msg)
            self.update_shop_stock_label()
        else:
            QMessageBox.warning(self, "Error", msg)
