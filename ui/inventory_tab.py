from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, 
                             QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, 
                             QDialog, QFormLayout, QLineEdit, QDoubleSpinBox, QSpinBox, QMessageBox)
from PySide6.QtCore import Qt
import database

class InventoryTab(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.refresh_data()
        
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
        filter_layout.setSpacing(15)
        
        filter_layout.addWidget(QLabel("Location Type:"))
        self.combo_filter_type = QComboBox()
        self.combo_filter_type.addItems(["All", "godown", "shop", "cold storage"])
        self.combo_filter_type.currentTextChanged.connect(self.populate_filter_names)
        filter_layout.addWidget(self.combo_filter_type)
        
        filter_layout.addWidget(QLabel("Location Name:"))
        self.combo_filter_name = QComboBox()
        self.combo_filter_name.currentTextChanged.connect(self.load_inventory)
        filter_layout.addWidget(self.combo_filter_name)
        
        filter_layout.addWidget(QLabel("Search Product:"))
        self.txt_search = QLineEdit()
        self.txt_search.setPlaceholderText("Search product name...")
        self.txt_search.textChanged.connect(self.load_inventory)
        filter_layout.addWidget(self.txt_search)
        
        # Refresh Button
        btn_refresh = QPushButton("Refresh")
        btn_refresh.clicked.connect(self.refresh_data)
        filter_layout.addWidget(btn_refresh)
        
        layout.addLayout(filter_layout)
        
        # Unified Inventory Table
        # Columns: name | P - price | MRP | Quantity | type (variety) | location type | location name
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            "name", 
            "P - price", 
            "MRP", 
            "Quantity", 
            "type", 
            "location type",
            "location name"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setStyleSheet("background-color: #1e293b; border: 1px solid #334155; border-radius: 8px;")
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        layout.addWidget(self.table)
        
        self.setLayout(layout)
        
    def refresh_data(self):
        """
        Reloads the locations list for filters and refreshes the inventory view.
        """
        self.populate_filter_names()
        self.load_inventory()
        
    def populate_filter_names(self):
        self.combo_filter_name.blockSignals(True)
        self.combo_filter_name.clear()
        self.combo_filter_name.addItem("All")
        
        selected_type = self.combo_filter_type.currentText()
        if selected_type == "All":
            for t in ["godown", "shop", "cold storage"]:
                self.combo_filter_name.addItems(database.get_location_names(t))
        else:
            self.combo_filter_name.addItems(database.get_location_names(selected_type))
            
        self.combo_filter_name.blockSignals(False)
        self.load_inventory()

    def load_inventory(self):
        self.table.setRowCount(0)
        rows = database.get_inventory()
        
        filter_type = self.combo_filter_type.currentText()
        filter_name = self.combo_filter_name.currentText()
        search_query = self.txt_search.text().strip().lower()
        
        filtered_rows = []
        for r in rows:
            # 1. Filter by location type
            if filter_type != "All" and r['location_type'] != filter_type:
                continue
            # 2. Filter by location name
            if filter_name != "All" and r['location_name'] != filter_name:
                continue
            # 3. Filter by search query
            if search_query and search_query not in str(r['name']).lower():
                continue
            filtered_rows.append(r)
            
        for i, row in enumerate(filtered_rows):
            self.table.insertRow(i)
            self.table.setItem(i, 0, QTableWidgetItem(str(row['name'])))
            self.table.setItem(i, 1, QTableWidgetItem(f"{row['purchase_price']:.2f}"))
            self.table.setItem(i, 2, QTableWidgetItem(f"{row['mrp']:.2f}"))
            self.table.setItem(i, 3, QTableWidgetItem(str(row['quantity'])))
            self.table.setItem(i, 4, QTableWidgetItem(str(row['product_type'] or '')))
            self.table.setItem(i, 5, QTableWidgetItem(str(row['location_type'])))
            self.table.setItem(i, 6, QTableWidgetItem(str(row['location_name'])))
            
            # Make columns read-only
            for col in range(7):
                self.table.item(i, col).setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)

    def open_add_update_dialog(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Add or Update Inventory Record")
        dialog_layout = QVBoxLayout(dialog)
        form = QFormLayout()
        
        txt_name = QLineEdit()
        txt_name.setPlaceholderText("e.g. Cashew nuts")
        
        num_purchase = QDoubleSpinBox()
        num_purchase.setRange(0, 100000)
        num_purchase.setSingleStep(5)
        
        num_mrp = QDoubleSpinBox()
        num_mrp.setRange(0, 100000)
        num_mrp.setSingleStep(5)
        
        num_qty = QSpinBox()
        num_qty.setRange(0, 1000000)
        num_qty.setValue(100)
        
        txt_prod_type = QLineEdit()
        txt_prod_type.setPlaceholderText("e.g. W-180")
        
        combo_loc_type = QComboBox()
        combo_loc_type.addItems(["godown", "shop", "cold storage"])
        
        combo_loc_name = QComboBox()
        
        def populate_dialog_names():
            combo_loc_name.clear()
            selected_type = combo_loc_type.currentText()
            names = database.get_location_names(selected_type)
            combo_loc_name.addItems(names)
            
        combo_loc_type.currentTextChanged.connect(populate_dialog_names)
        populate_dialog_names()
        
        # If a row is selected in table, pre-fill dialog details
        selected_ranges = self.table.selectedRanges()
        if selected_ranges:
            row = selected_ranges[0].topRow()
            txt_name.setText(self.table.item(row, 0).text())
            num_purchase.setValue(float(self.table.item(row, 1).text()))
            num_mrp.setValue(float(self.table.item(row, 2).text()))
            num_qty.setValue(int(self.table.item(row, 3).text()))
            txt_prod_type.setText(self.table.item(row, 4).text())
            combo_loc_type.setCurrentText(self.table.item(row, 5).text())
            populate_dialog_names()
            combo_loc_name.setCurrentText(self.table.item(row, 6).text())
            
        form.addRow("Product Name (name):", txt_name)
        form.addRow("Purchase Price (P - price):", num_purchase)
        form.addRow("MRP:", num_mrp)
        form.addRow("Quantity:", num_qty)
        form.addRow("Variety / Grade (type):", txt_prod_type)
        form.addRow("Location Type:", combo_loc_type)
        form.addRow("Location Name (suggested):", combo_loc_name)
        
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
            prod_type = txt_prod_type.text().strip()
            loc_type = combo_loc_type.currentText().strip()
            loc_name = combo_loc_name.currentText().strip()
            
            if not name or not loc_name:
                QMessageBox.warning(dialog, "Warning", "Product name and Location name are required! Please register a location in the Manage Locations tab if the dropdown is empty.")
                return
                
            database.update_inventory(name, purchase, mrp, qty, prod_type, loc_type, loc_name)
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
        prod_type = self.table.item(row, 4).text()
        loc_type = self.table.item(row, 5).text()
        loc_name = self.table.item(row, 6).text()
        
        reply = QMessageBox.question(self, "Confirm Delete", 
                                     f"Are you sure you want to delete the inventory record for product '{name}' variety '{prod_type}' at {loc_type} '{loc_name}'?",
                                     QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
                                     
        if reply == QMessageBox.Yes:
            database.delete_inventory_item(name, prod_type, loc_type, loc_name)
            QMessageBox.information(self, "Success", "Record deleted successfully.")
            self.load_inventory()
