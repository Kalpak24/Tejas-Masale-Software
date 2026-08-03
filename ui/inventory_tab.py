from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, 
                             QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, 
                             QDialog, QFormLayout, QLineEdit, QDoubleSpinBox, QSpinBox, QMessageBox)
from PySide6.QtCore import Qt
import database

class InventoryTab(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.load_locations()
        
    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Header Row
        header_layout = QHBoxLayout()
        header = QLabel("Inventory Management")
        header.setStyleSheet("font-size: 24px; font-weight: bold; color: #f8fafc;")
        header_layout.addWidget(header)
        
        # Action Buttons
        btn_add_product = QPushButton("Add New Product Catalog")
        btn_add_product.setObjectName("PrimaryButton")
        btn_add_product.clicked.connect(self.open_add_product_dialog)
        
        btn_add_location = QPushButton("Add Godown/Shop")
        btn_add_location.clicked.connect(self.open_add_location_dialog)
        
        header_layout.addStretch()
        header_layout.addWidget(btn_add_product)
        header_layout.addWidget(btn_add_location)
        layout.addLayout(header_layout)
        
        # Location Selector Row
        selector_layout = QHBoxLayout()
        selector_layout.setSpacing(15)
        
        selector_layout.addWidget(QLabel("Location Type:"))
        self.combo_type = QComboBox()
        self.combo_type.addItems(["Godowns", "Shops"])
        self.combo_type.currentIndexChanged.connect(self.load_locations)
        selector_layout.addWidget(self.combo_type)
        
        selector_layout.addWidget(QLabel("Location Name:"))
        self.combo_location = QComboBox()
        self.combo_location.currentIndexChanged.connect(self.load_inventory)
        selector_layout.addWidget(self.combo_location)
        
        # Refresh Button
        btn_refresh = QPushButton("Refresh")
        btn_refresh.clicked.connect(self.load_inventory)
        selector_layout.addWidget(btn_refresh)
        
        selector_layout.addStretch()
        layout.addLayout(selector_layout)
        
        # Inventory Table
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["Product ID", "SKU", "Product Name", "Purchase Price (Rs.)", "MRP (Rs.)", "Quantity"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setStyleSheet("background-color: #1e293b; border: 1px solid #334155; border-radius: 8px;")
        
        # Hide ID column
        self.table.setColumnHidden(0, True)
        
        layout.addWidget(self.table)
        
        # Bottom controls for editing stock
        edit_layout = QHBoxLayout()
        btn_edit_stock = QPushButton("Update / Add Stock for Product")
        btn_edit_stock.setObjectName("PrimaryButton")
        btn_edit_stock.clicked.connect(self.open_update_stock_dialog)
        edit_layout.addWidget(btn_edit_stock)
        edit_layout.addStretch()
        layout.addLayout(edit_layout)
        
        self.setLayout(layout)
        
    def load_locations(self):
        self.combo_location.blockSignals(True)
        self.combo_location.clear()
        
        loc_type = self.combo_type.currentText()
        if loc_type == "Godowns":
            locations = database.get_godowns()
        else:
            locations = database.get_shops()
            
        for loc in locations:
            self.combo_location.addItem(loc['name'], loc['id'])
            
        self.combo_location.blockSignals(False)
        self.load_inventory()
        
    def load_inventory(self):
        loc_id = self.combo_location.currentData()
        if not loc_id:
            self.table.setRowCount(0)
            return
            
        loc_type = self.combo_type.currentText()
        if loc_type == "Godowns":
            rows = database.get_godown_inventory(loc_id)
        else:
            rows = database.get_shop_inventory(loc_id)
            
        self.table.setRowCount(0)
        for i, row in enumerate(rows):
            self.table.insertRow(i)
            self.table.setItem(i, 0, QTableWidgetItem(str(row['product_id'])))
            self.table.setItem(i, 1, QTableWidgetItem(str(row['sku'] or 'N/A')))
            self.table.setItem(i, 2, QTableWidgetItem(str(row['product_name'])))
            self.table.setItem(i, 3, QTableWidgetItem(f"{row['purchase_price']:.2f}"))
            self.table.setItem(i, 4, QTableWidgetItem(f"{row['mrp']:.2f}"))
            self.table.setItem(i, 5, QTableWidgetItem(str(row['quantity'])))
            
            # Make fields read-only
            for col in range(6):
                self.table.item(i, col).setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)

    def open_add_product_dialog(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Add New Product Catalog")
        dialog_layout = QVBoxLayout(dialog)
        form = QFormLayout()
        
        txt_name = QLineEdit()
        txt_sku = QLineEdit()
        txt_desc = QLineEdit()
        
        form.addRow("Product Name:", txt_name)
        form.addRow("SKU / Code:", txt_sku)
        form.addRow("Description:", txt_desc)
        
        dialog_layout.addLayout(form)
        
        buttons = QHBoxLayout()
        btn_save = QPushButton("Save")
        btn_save.setObjectName("PrimaryButton")
        btn_cancel = QPushButton("Cancel")
        buttons.addWidget(btn_save)
        buttons.addWidget(btn_cancel)
        dialog_layout.addLayout(buttons)
        
        def save():
            name = txt_name.text().strip()
            sku = txt_sku.text().strip()
            desc = txt_desc.text().strip()
            if not name or not sku:
                QMessageBox.warning(dialog, "Warning", "Name and SKU are required!")
                return
            pid = database.add_product(name, sku, desc)
            if pid:
                QMessageBox.information(dialog, "Success", f"Product '{name}' added successfully to catalog.")
                dialog.accept()
                self.load_inventory()
            else:
                QMessageBox.warning(dialog, "Error", "Product or SKU already exists!")
                
        btn_save.clicked.connect(save)
        btn_cancel.clicked.connect(dialog.reject)
        
        dialog.exec()

    def open_add_location_dialog(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Add Location")
        dialog_layout = QVBoxLayout(dialog)
        form = QFormLayout()
        
        combo_loc_type = QComboBox()
        combo_loc_type.addItems(["Godown", "Shop"])
        txt_name = QLineEdit()
        txt_address = QLineEdit()
        
        form.addRow("Type:", combo_loc_type)
        form.addRow("Name:", txt_name)
        form.addRow("Location/Address:", txt_address)
        
        dialog_layout.addLayout(form)
        
        buttons = QHBoxLayout()
        btn_save = QPushButton("Save")
        btn_save.setObjectName("PrimaryButton")
        btn_cancel = QPushButton("Cancel")
        buttons.addWidget(btn_save)
        buttons.addWidget(btn_cancel)
        dialog_layout.addLayout(buttons)
        
        def save():
            loc_type = combo_loc_type.currentText().lower()
            name = txt_name.text().strip()
            address = txt_address.text().strip()
            if not name:
                QMessageBox.warning(dialog, "Warning", "Name is required!")
                return
            if loc_type == "godown":
                res = database.add_godown(name, address)
            else:
                res = database.add_shop(name, address)
                
            if res:
                QMessageBox.information(dialog, "Success", f"Location '{name}' added successfully.")
                dialog.accept()
                self.load_locations()
            else:
                QMessageBox.warning(dialog, "Error", "Location name already exists!")
                
        btn_save.clicked.connect(save)
        btn_cancel.clicked.connect(dialog.reject)
        
        dialog.exec()

    def open_update_stock_dialog(self):
        loc_id = self.combo_location.currentData()
        if not loc_id:
            QMessageBox.warning(self, "Warning", "Please select a location first.")
            return
            
        dialog = QDialog(self)
        dialog.setWindowTitle("Update Stock Levels")
        dialog_layout = QVBoxLayout(dialog)
        form = QFormLayout()
        
        # Product Selector
        combo_prods = QComboBox()
        products = database.get_products()
        for prod in products:
            combo_prods.addItem(prod['name'], prod['id'])
            
        num_purchase = QDoubleSpinBox()
        num_purchase.setRange(0, 100000)
        num_purchase.setSingleStep(5)
        
        num_mrp = QDoubleSpinBox()
        num_mrp.setRange(0, 100000)
        num_mrp.setSingleStep(5)
        
        num_qty = QSpinBox()
        num_qty.setRange(0, 1000000)
        num_qty.setValue(100)
        
        # Prepopulate values if product selected already exists in this location's table
        def prod_changed():
            prod_id = combo_prods.currentData()
            loc_type = self.combo_type.currentText()
            # Search table rows for existing product
            found = False
            for row in range(self.table.rowCount()):
                if self.table.item(row, 0).text() == prod_id:
                    num_purchase.setValue(float(self.table.item(row, 3).text()))
                    num_mrp.setValue(float(self.table.item(row, 4).text()))
                    num_qty.setValue(int(self.table.item(row, 5).text()))
                    found = True
                    break
            if not found:
                num_purchase.setValue(0.0)
                num_mrp.setValue(0.0)
                num_qty.setValue(0)
                
        combo_prods.currentIndexChanged.connect(prod_changed)
        if products:
            prod_changed()
            
        form.addRow("Product:", combo_prods)
        form.addRow("Purchase Price (Rs.):", num_purchase)
        form.addRow("MRP (Rs.):", num_mrp)
        form.addRow("Stock Quantity:", num_qty)
        
        dialog_layout.addLayout(form)
        
        buttons = QHBoxLayout()
        btn_save = QPushButton("Save")
        btn_save.setObjectName("PrimaryButton")
        btn_cancel = QPushButton("Cancel")
        buttons.addWidget(btn_save)
        buttons.addWidget(btn_cancel)
        dialog_layout.addLayout(buttons)
        
        def save():
            prod_id = combo_prods.currentData()
            if not prod_id:
                return
            loc_type = self.combo_type.currentText().lower()
            # Strip "s" from "godowns" or "shops" to match "godown" or "shop"
            if loc_type == "godowns":
                loc_type = "godown"
            else:
                loc_type = "shop"
                
            database.update_inventory_price_qty(
                loc_type, loc_id, prod_id, 
                num_purchase.value(), num_mrp.value(), num_qty.value()
            )
            QMessageBox.information(dialog, "Success", "Stock levels updated successfully.")
            dialog.accept()
            self.load_inventory()
            
        btn_save.clicked.connect(save)
        btn_cancel.clicked.connect(dialog.reject)
        
        dialog.exec()
