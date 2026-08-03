from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, 
                             QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, 
                             QComboBox, QFormLayout, QMessageBox, QStackedWidget, QFrame)
from PySide6.QtCore import Qt
import database

class LocationsTab(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.load_locations()
        
    def init_ui(self):
        # We will use QStackedWidget to separate Locked and Unlocked views
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        
        self.stacked_widget = QStackedWidget()
        self.main_layout.addWidget(self.stacked_widget)
        
        # 1. Locked Screen
        self.locked_widget = QWidget()
        locked_layout = QVBoxLayout(self.locked_widget)
        locked_layout.setAlignment(Qt.AlignCenter)
        locked_layout.setSpacing(15)
        
        lbl_lock_title = QLabel("Locations Management (Protected)")
        lbl_lock_title.setStyleSheet("font-size: 20px; font-weight: bold; color: #f8fafc;")
        
        lbl_lock_desc = QLabel("Please enter password to view and modify Locations")
        lbl_lock_desc.setStyleSheet("color: #64748b; font-size: 13px;")
        
        self.txt_pass = QLineEdit()
        self.txt_pass.setEchoMode(QLineEdit.Password)
        self.txt_pass.setPlaceholderText("Enter Password")
        self.txt_pass.setFixedWidth(200)
        self.txt_pass.returnPressed.connect(self.check_unlock)
        
        btn_unlock = QPushButton("Unlock Tab")
        btn_unlock.setObjectName("PrimaryButton")
        btn_unlock.setFixedWidth(200)
        btn_unlock.clicked.connect(self.check_unlock)
        
        locked_layout.addWidget(lbl_lock_title, alignment=Qt.AlignCenter)
        locked_layout.addWidget(lbl_lock_desc, alignment=Qt.AlignCenter)
        locked_layout.addWidget(self.txt_pass, alignment=Qt.AlignCenter)
        locked_layout.addWidget(btn_unlock, alignment=Qt.AlignCenter)
        
        self.stacked_widget.addWidget(self.locked_widget)
        
        # 2. Unlocked Screen
        self.unlocked_widget = QWidget()
        unlocked_layout = QHBoxLayout(self.unlocked_widget)
        unlocked_layout.setContentsMargins(20, 20, 20, 20)
        unlocked_layout.setSpacing(20)
        
        # Unlocked: Left Column (Table list)
        left_col = QVBoxLayout()
        left_col.setSpacing(15)
        
        header_row = QHBoxLayout()
        lbl_unlocked_title = QLabel("Manage Locations")
        lbl_unlocked_title.setStyleSheet("font-size: 24px; font-weight: bold; color: #f8fafc;")
        header_row.addWidget(lbl_unlocked_title)
        
        header_row.addStretch()
        
        btn_lock = QPushButton("Lock Tab")
        btn_lock.setObjectName("DangerButton")
        btn_lock.clicked.connect(self.lock_tab)
        header_row.addWidget(btn_lock)
        left_col.addLayout(header_row)
        
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Type", "Location Name", "Address / Details"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setStyleSheet("background-color: #1e293b; border: 1px solid #334155; border-radius: 8px;")
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.itemSelectionChanged.connect(self.fill_form_from_selection)
        left_col.addWidget(self.table)
        
        # Unlocked: Right Column (Form panel)
        right_col = QVBoxLayout()
        right_col.setSpacing(15)
        
        # Form Container Frame
        form_frame = QFrame()
        form_frame.setStyleSheet("background-color: #1e293b; border: 1px solid #334155; border-radius: 12px;")
        form_layout = QVBoxLayout(form_frame)
        form_layout.setContentsMargins(20, 20, 20, 20)
        form_layout.setSpacing(15)
        
        lbl_form_title = QLabel("Add / Update Location")
        lbl_form_title.setStyleSheet("font-size: 16px; font-weight: bold; color: #f97316;")
        form_layout.addWidget(lbl_form_title)
        
        form_fields = QFormLayout()
        form_fields.setSpacing(10)
        
        self.combo_type = QComboBox()
        self.combo_type.addItems(["godown", "shop", "cold storage"])
        
        self.txt_name = QLineEdit()
        self.txt_name.setPlaceholderText("e.g. Cold Storage Alpha")
        
        self.txt_address = QLineEdit()
        self.txt_address.setPlaceholderText("Address or descriptions")
        
        form_fields.addRow("Location Type:", self.combo_type)
        form_fields.addRow("Location Name:", self.txt_name)
        form_fields.addRow("Address / Desc:", self.txt_address)
        form_layout.addLayout(form_fields)
        
        # Form Action Buttons
        btn_layout = QHBoxLayout()
        self.btn_save = QPushButton("Add Location")
        self.btn_save.setObjectName("PrimaryButton")
        self.btn_save.clicked.connect(self.save_location)
        
        self.btn_delete = QPushButton("Delete Selected")
        self.btn_delete.setObjectName("DangerButton")
        self.btn_delete.clicked.connect(self.delete_location)
        self.btn_delete.setEnabled(False)
        
        btn_layout.addWidget(self.btn_save)
        btn_layout.addWidget(self.btn_delete)
        form_layout.addLayout(btn_layout)
        
        btn_clear = QPushButton("Clear Form")
        btn_clear.clicked.connect(self.clear_form)
        form_layout.addWidget(btn_clear)
        
        right_col.addWidget(form_frame)
        right_col.addStretch()
        
        # Assemble Unlocked Panel
        unlocked_layout.addLayout(left_col, 2)
        unlocked_layout.addLayout(right_col, 1)
        
        self.stacked_widget.addWidget(self.unlocked_widget)
        
        # Active selected location ID tracker
        self.current_loc_id = None
        
    def check_unlock(self):
        password = self.txt_pass.text()
        if password == "1234":
            self.stacked_widget.setCurrentIndex(1)
            self.txt_pass.clear()
            self.load_locations()
        else:
            QMessageBox.warning(self, "Access Denied", "Incorrect Password! Try '1234'.")
            self.txt_pass.clear()
            
    def lock_tab(self):
        self.stacked_widget.setCurrentIndex(0)
        self.clear_form()
        
    def load_locations(self):
        self.table.setRowCount(0)
        self.locations_list = database.get_locations()
        
        for i, row in enumerate(self.locations_list):
            self.table.insertRow(i)
            self.table.setItem(i, 0, QTableWidgetItem(str(row['type'])))
            self.table.setItem(i, 1, QTableWidgetItem(str(row['name'])))
            self.table.setItem(i, 2, QTableWidgetItem(str(row['address'] or '')))
            
            # Make columns read-only
            for col in range(3):
                self.table.item(i, col).setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)
                
    def fill_form_from_selection(self):
        selected_ranges = self.table.selectedRanges()
        if not selected_ranges:
            self.current_loc_id = None
            self.btn_save.setText("Add Location")
            self.btn_delete.setEnabled(False)
            return
            
        row = selected_ranges[0].topRow()
        loc_data = self.locations_list[row]
        self.current_loc_id = loc_data['id']
        
        self.combo_type.setCurrentText(loc_data['type'])
        self.txt_name.setText(loc_data['name'])
        self.txt_address.setText(loc_data['address'] or '')
        
        self.btn_save.setText("Update Location")
        self.btn_delete.setEnabled(True)
        
    def clear_form(self):
        self.table.clearSelection()
        self.current_loc_id = None
        self.txt_name.clear()
        self.txt_address.clear()
        self.btn_save.setText("Add Location")
        self.btn_delete.setEnabled(False)
        
    def save_location(self):
        loc_type = self.combo_type.currentText()
        name = self.txt_name.text().strip()
        address = self.txt_address.text().strip()
        
        if not name:
            QMessageBox.warning(self, "Warning", "Location name is required.")
            return
            
        if self.current_loc_id:
            # Update
            success = database.update_location(self.current_loc_id, loc_type, name, address)
            if success:
                QMessageBox.information(self, "Success", "Location updated successfully.")
                self.clear_form()
                self.load_locations()
            else:
                QMessageBox.warning(self, "Error", "Failed to update. Make sure the name is unique.")
        else:
            # Add
            lid = database.add_location(loc_type, name, address)
            if lid:
                QMessageBox.information(self, "Success", "Location added successfully.")
                self.clear_form()
                self.load_locations()
            else:
                QMessageBox.warning(self, "Error", "Failed to add. Make sure the name is unique.")
                
    def delete_location(self):
        if not self.current_loc_id:
            return
            
        reply = QMessageBox.question(self, "Confirm Delete", 
                                     f"Are you sure you want to delete this location? Any inventory associated with this location will remain but its location reference will be orphaned.",
                                     QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
                                     
        if reply == QMessageBox.Yes:
            database.delete_location(self.current_loc_id)
            QMessageBox.information(self, "Success", "Location deleted successfully.")
            self.clear_form()
            self.load_locations()
