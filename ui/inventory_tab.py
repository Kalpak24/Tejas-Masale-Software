from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, 
                             QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, 
                             QDialog, QFormLayout, QLineEdit, QDoubleSpinBox, QSpinBox, QMessageBox)
from PySide6.QtCore import Qt
import database

class InventoryTab(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.load_inventory()
        
    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Header Row
        header_layout = QHBoxLayout()
        header = QLabel("Inventory Records")
        header.setStyleSheet("font-size: 24px; font-weight: bold; color: #f8fafc;")
        header_layout.addWidget(header)
        
        header_layout.addStretch()
        
        # Action Buttons
        btn_add_entry = QPushButton("Add/Update Stock Record")
        btn_add_entry.setObjectName("PrimaryButton")
        btn_add_entry.clicked.connect(self.open_add_update_dialog)
        header_layout.addWidget(btn_add_entry)
        
        btn_delete_entry = QPushButton("Delete Selected")
        btn_delete_entry.setObjectName("DangerButton")
        btn_delete_entry.clicked.connect(self.delete_selected_record)
        header_layout.addWidget(btn_delete_entry)
        
        layout.addLayout(header_layout)
        
        # Filter row
        filter_layout = QHBoxLayout()
        filter_layout.addWidget(QLabel("Search / Filter Name:"))
        self.txt_search = QLineEdit()
        self.txt_search.setPlaceholderText("Search by product name or location name...")
        self.txt_search.textChanged.connect(self.load_inventory)
        filter_layout.addWidget(self.txt_search)
        
        # Refresh Button
        btn_refresh = QPushButton("Refresh")
        btn_refresh.clicked.connect(self.load_inventory)
        filter_layout.addWidget(btn_refresh)
        
        layout.addLayout(filter_layout)
        
        # Unified Inventory Table
        # Structure: name | purchase - price | MRP | Quantity | type | type name
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            "name", 
            "purchase - price", 
            "MRP", 
            "Quantity", 
            "type", 
            "type name"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setStyleSheet("background-color: #1e293b; border: 1px solid #334155; border-radius: 8px;")
        layout.addWidget(self.table)
        
        self.setLayout(layout)
        
    def load_inventory(self):
        self.table.setRowCount(0)
        rows = database.get_inventory()
        search_query = self.txt_search.text().strip().lower()
        
        filtered_rows = []
        for r in rows:
            # Filter matches product name or type name or type
            if search_query:
                name = str(r['name']).lower()
                tname = str(r['type_name']).lower()
                ttype = str(r['type']).lower()
                if search_query not in name and search_query not in tname and search_query not in ttype:
                    continue
            filtered_rows.append(r)
            
        for i, row in enumerate(filtered_rows):
            self.table.insertRow(i)
            self.table.setItem(i, 0, QTableWidgetItem(str(row['name'])))
            self.table.setItem(i, 1, QTableWidgetItem(f"{row['purchase_price']:.2f}"))
            self.table.setItem(i, 2, QTableWidgetItem(f"{row['mrp']:.2f}"))
            self.table.setItem(i, 3, QTableWidgetItem(str(row['quantity'])))
            self.table.setItem(i, 4, QTableWidgetItem(str(row['type'])))
            self.table.setItem(i, 5, QTableWidgetItem(str(row['type_name'])))
            
            # Make columns read-only
            for col in range(6):
                self.table.item(i, col).setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)

    def open_add_update_dialog(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Add or Update Inventory Record")
        dialog_layout = QVBoxLayout(dialog)
        form = QFormLayout()
        
        txt_name = QLineEdit()
        txt_name.setPlaceholderText("e.g. Tejas Haldi Powder 200g")
        
        num_purchase = QDoubleSpinBox()
        num_purchase.setRange(0, 100000)
        num_purchase.setSingleStep(5)
        
        num_mrp = QDoubleSpinBox()
        num_mrp.setRange(0, 100000)
        num_mrp.setSingleStep(5)
        
        num_qty = QSpinBox()
        num_qty.setRange(0, 1000000)
        num_qty.setValue(100)
        
        combo_type = QComboBox()
        combo_type.addItems(["godown", "shop"])
        
        txt_type_name = QLineEdit()
        txt_type_name.setPlaceholderText("e.g. Main Godown A, Outlet 1")
        
        # If a row is selected in table, pre-fill dialog details
        selected_ranges = self.table.selectedRanges()
        if selected_ranges:
            row = selected_ranges[0].topRow()
            txt_name.setText(self.table.item(row, 0).text())
            num_purchase.setValue(float(self.table.item(row, 1).text()))
            num_mrp.setValue(float(self.table.item(row, 2).text()))
            num_qty.setValue(int(self.table.item(row, 3).text()))
            combo_type.setCurrentText(self.table.item(row, 4).text())
            txt_type_name.setText(self.table.item(row, 5).text())
            
        form.addRow("Product Name (name):", txt_name)
        form.addRow("Purchase Price (purchase - price):", num_purchase)
        form.addRow("MRP:", num_mrp)
        form.addRow("Quantity:", num_qty)
        form.addRow("Location Type (type):", combo_type)
        form.addRow("Location Name (type name):", txt_type_name)
        
        dialog_layout.addLayout(form)
        
        buttons = QHBoxLayout()
        btn_save = QPushButton("Save Record")
        btn_save.setObjectName("PrimaryButton")
        btn_cancel = QPushButton("Cancel")
        buttons.addWidget(btn_save)
        buttons.addWidget(btn_cancel)
        dialog_layout.addLayout(buttons)
        
        def save():
            name = txt_name.text().strip()
            purchase = num_purchase.value()
            mrp = num_mrp.value()
            qty = num_qty.value()
            item_type = combo_type.currentText().strip()
            type_name = txt_type_name.text().strip()
            
            if not name or not type_name:
                QMessageBox.warning(dialog, "Warning", "Product name and Location name are required!")
                return
                
            database.update_inventory(name, purchase, mrp, qty, item_type, type_name)
            QMessageBox.information(dialog, "Success", "Inventory record updated successfully.")
            dialog.accept()
            self.load_inventory()
            
        btn_save.clicked.connect(save)
        btn_cancel.clicked.connect(dialog.reject)
        
        dialog.exec()

    def delete_selected_record(self):
        selected_ranges = self.table.selectedRanges()
        if not selected_ranges:
            QMessageBox.warning(self, "Warning", "Please select a record from the table first.")
            return
            
        row = selected_ranges[0].topRow()
        name = self.table.item(row, 0).text()
        item_type = self.table.item(row, 4).text()
        type_name = self.table.item(row, 5).text()
        
        reply = QMessageBox.question(self, "Confirm Delete", 
                                     f"Are you sure you want to delete the inventory record for product '{name}' at {item_type} '{type_name}'?",
                                     QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
                                     
        if reply == QMessageBox.Yes:
            database.delete_inventory_item(name, item_type, type_name)
            QMessageBox.information(self, "Success", "Record deleted successfully.")
            self.load_inventory()
