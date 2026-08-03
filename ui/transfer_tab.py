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
        
        # Left Panel: Generic Stock Transfer
        grp_transfer = QGroupBox("Stock Transfer (Between Locations)")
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
        
        self.combo_trans_src_type = QComboBox()
        self.combo_trans_src_type.addItems(["godown", "shop", "cold storage"])
        self.combo_trans_src_name = QComboBox()
        
        self.combo_trans_tgt_type = QComboBox()
        self.combo_trans_tgt_type.addItems(["godown", "shop", "cold storage"])
        self.combo_trans_tgt_name = QComboBox()
        
        self.combo_trans_product = QComboBox()
        self.combo_trans_prod_type = QComboBox()
        
        self.lbl_src_stock = QLabel("Available Stock: -")
        self.lbl_src_stock.setStyleSheet("color: #94a3b8; font-style: italic;")
        
        self.num_trans_qty = QSpinBox()
        self.num_trans_qty.setRange(1, 100000)
        
        # Connections
        self.combo_trans_src_type.currentTextChanged.connect(self.populate_transfer_sources)
        self.combo_trans_src_name.currentTextChanged.connect(self.update_transfer_src_stock)
        self.combo_trans_tgt_type.currentTextChanged.connect(self.populate_transfer_targets)
        
        self.combo_trans_product.currentTextChanged.connect(self.populate_transfer_product_types)
        self.combo_trans_prod_type.currentTextChanged.connect(self.update_transfer_src_stock)
        
        trans_form.addRow("Source Type:", self.combo_trans_src_type)
        trans_form.addRow("Source Location (suggested):", self.combo_trans_src_name)
        trans_form.addRow("Target Type:", self.combo_trans_tgt_type)
        trans_form.addRow("Target Location (suggested):", self.combo_trans_tgt_name)
        trans_form.addRow("Product Name:", self.combo_trans_product)
        trans_form.addRow("Variety (type):", self.combo_trans_prod_type)
        trans_form.addRow("", self.lbl_src_stock)
        trans_form.addRow("Quantity to Transfer:", self.num_trans_qty)
        
        btn_do_transfer = QPushButton("Transfer Stock")
        btn_do_transfer.setObjectName("PrimaryButton")
        btn_do_transfer.clicked.connect(self.execute_transfer)
        trans_form.addRow("", btn_do_transfer)
        
        # Right Panel: Sales
        grp_sale = QGroupBox("Sales Log (Out of Locations)")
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
        
        self.combo_sale_src_type = QComboBox()
        self.combo_sale_src_type.addItems(["shop", "cold storage"])
        self.combo_sale_src_name = QComboBox()
        
        self.combo_sale_customer = QComboBox()
        
        self.combo_sale_product = QComboBox()
        self.combo_sale_prod_type = QComboBox()
        
        self.lbl_sale_stock = QLabel("Available Stock: - | MRP: -")
        self.lbl_sale_stock.setStyleSheet("color: #94a3b8; font-style: italic;")
        
        self.num_sale_qty = QSpinBox()
        self.num_sale_qty.setRange(1, 100000)
        
        self.num_sale_price = QDoubleSpinBox()
        self.num_sale_price.setRange(0, 100000)
        self.num_sale_price.setSingleStep(5)
        
        self.chk_credit = QCheckBox("Record on Customer Credit")
        self.chk_credit.setChecked(True)
        
        # Connections
        self.combo_sale_src_type.currentTextChanged.connect(self.populate_sale_sources)
        self.combo_sale_src_name.currentTextChanged.connect(self.update_sale_stock_label)
        
        self.combo_sale_product.currentTextChanged.connect(self.populate_sale_product_types)
        self.combo_sale_prod_type.currentTextChanged.connect(self.update_sale_stock_label)
        
        sale_form.addRow("Source Type:", self.combo_sale_src_type)
        sale_form.addRow("Source Location (suggested):", self.combo_sale_src_name)
        sale_form.addRow("Customer:", self.combo_sale_customer)
        sale_form.addRow("Product Name:", self.combo_sale_product)
        sale_form.addRow("Variety (type):", self.combo_sale_prod_type)
        sale_form.addRow("", self.lbl_sale_stock)
        sale_form.addRow("Quantity:", self.num_sale_qty)
        sale_form.addRow("Selling Price (per item/kg):", self.num_sale_price)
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
        # Load products
        self.combo_trans_product.blockSignals(True)
        self.combo_sale_product.blockSignals(True)
        self.combo_trans_product.clear()
        self.combo_sale_product.clear()
        products = database.get_product_names()
        self.combo_trans_product.addItems(products)
        self.combo_sale_product.addItems(products)
        self.combo_trans_product.blockSignals(False)
        self.combo_sale_product.blockSignals(False)
        
        # Load Customers
        self.combo_sale_customer.blockSignals(True)
        self.combo_sale_customer.clear()
        customers = database.get_customers()
        for c in customers:
            self.combo_sale_customer.addItem(c['name'], c['id'])
        self.combo_sale_customer.blockSignals(False)
        
        # Populate locations
        self.populate_transfer_sources()
        self.populate_transfer_targets()
        self.populate_sale_sources()
        
        # Populate product variety types
        self.populate_transfer_product_types()
        self.populate_sale_product_types()
        
    def populate_transfer_sources(self):
        self.combo_trans_src_name.blockSignals(True)
        self.combo_trans_src_name.clear()
        src_type = self.combo_trans_src_type.currentText()
        names = database.get_location_names(src_type)
        self.combo_trans_src_name.addItems(names)
        self.combo_trans_src_name.blockSignals(False)
        self.update_transfer_src_stock()
        
    def populate_transfer_targets(self):
        self.combo_trans_tgt_name.blockSignals(True)
        self.combo_trans_tgt_name.clear()
        tgt_type = self.combo_trans_tgt_type.currentText()
        names = database.get_location_names(tgt_type)
        self.combo_trans_tgt_name.addItems(names)
        self.combo_trans_tgt_name.blockSignals(False)
 
    def populate_sale_sources(self):
        self.combo_sale_src_name.blockSignals(True)
        self.combo_sale_src_name.clear()
        src_type = self.combo_sale_src_type.currentText()
        names = database.get_location_names(src_type)
        self.combo_sale_src_name.addItems(names)
        self.combo_sale_src_name.blockSignals(False)
        self.update_sale_stock_label()
 
    def populate_transfer_product_types(self):
        self.combo_trans_prod_type.blockSignals(True)
        self.combo_trans_prod_type.clear()
        prod = self.combo_trans_product.currentText()
        if prod:
            types = database.get_product_types(prod)
            self.combo_trans_prod_type.addItems(types)
        self.combo_trans_prod_type.blockSignals(False)
        self.update_transfer_src_stock()
 
    def populate_sale_product_types(self):
        self.combo_sale_prod_type.blockSignals(True)
        self.combo_sale_prod_type.clear()
        prod = self.combo_sale_product.currentText()
        if prod:
            types = database.get_product_types(prod)
            self.combo_sale_prod_type.addItems(types)
        self.combo_sale_prod_type.blockSignals(False)
        self.update_sale_stock_label()
 
    def update_transfer_src_stock(self):
        src_type = self.combo_trans_src_type.currentText()
        src_name = self.combo_trans_src_name.currentText()
        product_name = self.combo_trans_product.currentText()
        prod_type = self.combo_trans_prod_type.currentText()
        
        if not src_name or not product_name:
            self.lbl_src_stock.setText("Available Stock: -")
            return
            
        with database.get_connection() as conn:
            row = conn.execute("""
                SELECT quantity FROM inventory 
                WHERE name = ? AND product_type = ? AND location_type = ? AND location_name = ?
            """, (product_name, prod_type, src_type, src_name)).fetchone()
            
        qty = row['quantity'] if row else 0
        self.lbl_src_stock.setText(f"Available Stock: {qty} items")
        self.num_trans_qty.setMaximum(max(qty, 1))
 
    def update_sale_stock_label(self):
        src_type = self.combo_sale_src_type.currentText()
        src_name = self.combo_sale_src_name.currentText()
        product_name = self.combo_sale_product.currentText()
        prod_type = self.combo_sale_prod_type.currentText()
        
        if not src_name or not product_name:
            self.lbl_sale_stock.setText("Available Stock: - | MRP: -")
            return
            
        with database.get_connection() as conn:
            row = conn.execute("""
                SELECT quantity, mrp FROM inventory 
                WHERE name = ? AND product_type = ? AND location_type = ? AND location_name = ?
            """, (product_name, prod_type, src_type, src_name)).fetchone()
            
        qty = row['quantity'] if row else 0
        mrp = row['mrp'] if row else 0.0
        
        self.lbl_sale_stock.setText(f"Available Stock: {qty} items | MRP: Rs. {mrp:.2f}")
        self.num_sale_qty.setMaximum(max(qty, 1))
        self.num_sale_price.setValue(mrp)
        
    def execute_transfer(self):
        src_type = self.combo_trans_src_type.currentText()
        src_name = self.combo_trans_src_name.currentText()
        tgt_type = self.combo_trans_tgt_type.currentText()
        tgt_name = self.combo_trans_tgt_name.currentText()
        product_name = self.combo_trans_product.currentText()
        prod_type = self.combo_trans_prod_type.currentText()
        qty = self.num_trans_qty.value()
        
        if not src_name or not tgt_name or not product_name:
            QMessageBox.warning(self, "Warning", "Please select valid Source, Target, and Product.")
            return
            
        if src_type == tgt_type and src_name == tgt_name:
            QMessageBox.warning(self, "Warning", "Source and Target locations cannot be identical.")
            return
            
        success, msg = database.transfer_stock(src_type, src_name, tgt_type, tgt_name, product_name, prod_type, qty)
        if success:
            QMessageBox.information(self, "Success", msg)
            self.update_transfer_src_stock()
            self.update_sale_stock_label()
        else:
            QMessageBox.warning(self, "Error", msg)
 
    def execute_sale(self):
        src_type = self.combo_sale_src_type.currentText()
        src_name = self.combo_sale_src_name.currentText()
        customer_id = self.combo_sale_customer.currentData()
        product_name = self.combo_sale_product.currentText()
        prod_type = self.combo_sale_prod_type.currentText()
        qty = self.num_sale_qty.value()
        price = self.num_sale_price.value()
        is_credit = self.chk_credit.isChecked()
        
        if not src_name or not product_name:
            QMessageBox.warning(self, "Warning", "Please select valid Source Location and Product.")
            return
            
        success, msg = database.record_sale(
            src_type, src_name, customer_id, product_name, prod_type, qty, price, is_credit, 
            notes=f"Sold at Rs. {price}/item/kg"
        )
        if success:
            QMessageBox.information(self, "Success", msg)
            self.update_sale_stock_label()
        else:
            QMessageBox.warning(self, "Error", msg)
