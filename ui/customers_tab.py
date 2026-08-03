from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget, 
                             QTableWidgetItem, QHeaderView, QPushButton, QDialog, QFormLayout, 
                             QLineEdit, QDoubleSpinBox, QMessageBox)
from PySide6.QtCore import Qt
import database

class CustomersTab(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.load_customers()
        
    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Header Row
        header_layout = QHBoxLayout()
        header = QLabel("Customer Credit Management")
        header.setStyleSheet("font-size: 24px; font-weight: bold; color: #f8fafc;")
        header_layout.addWidget(header)
        
        btn_add_customer = QPushButton("Add New Customer")
        btn_add_customer.setObjectName("PrimaryButton")
        btn_add_customer.clicked.connect(self.open_add_customer_dialog)
        header_layout.addStretch()
        header_layout.addWidget(btn_add_customer)
        layout.addLayout(header_layout)
        
        # Customers Table
        self.table_customers = QTableWidget()
        self.table_customers.setColumnCount(4)
        self.table_customers.setHorizontalHeaderLabels(["ID", "Customer Name", "Phone", "Outstanding Credit Balance (Rs.)"])
        self.table_customers.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table_customers.setStyleSheet("background-color: #1e293b; border: 1px solid #334155; border-radius: 8px;")
        self.table_customers.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table_customers.setColumnHidden(0, True)
        self.table_customers.itemSelectionChanged.connect(self.customer_selected)
        layout.addWidget(self.table_customers)
        
        # Action Buttons Row
        actions_layout = QHBoxLayout()
        
        btn_record_payment = QPushButton("Record Payment Received")
        btn_record_payment.setObjectName("PrimaryButton")
        btn_record_payment.clicked.connect(self.open_payment_dialog)
        actions_layout.addWidget(btn_record_payment)
        actions_layout.addStretch()
        layout.addLayout(actions_layout)
        
        # Transaction History Header
        history_header = QLabel("Customer Transaction & Credit History")
        history_header.setStyleSheet("font-size: 16px; font-weight: bold; color: #f8fafc; margin-top: 10px;")
        layout.addWidget(history_header)
        
        # Transaction Table
        self.table_history = QTableWidget()
        self.table_history.setColumnCount(4)
        self.table_history.setHorizontalHeaderLabels(["Date", "Type", "Amount (Rs.)", "Notes"])
        self.table_history.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table_history.setStyleSheet("background-color: #1e293b; border: 1px solid #334155; border-radius: 8px;")
        self.table_history.setEditTriggers(QTableWidget.NoEditTriggers)
        layout.addWidget(self.table_history)
        
        self.setLayout(layout)
        
    def load_customers(self):
        self.table_customers.blockSignals(True)
        self.table_customers.setRowCount(0)
        customers = database.get_customers()
        for i, c in enumerate(customers):
            self.table_customers.insertRow(i)
            self.table_customers.setItem(i, 0, QTableWidgetItem(c['id']))
            self.table_customers.setItem(i, 1, QTableWidgetItem(c['name']))
            self.table_customers.setItem(i, 2, QTableWidgetItem(c['phone'] or 'N/A'))
            self.table_customers.setItem(i, 3, QTableWidgetItem(f"{c['credit_balance']:.2f}"))
            
            for col in range(4):
                self.table_customers.item(i, col).setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)
        self.table_customers.blockSignals(False)
        self.table_history.setRowCount(0)
        
    def customer_selected(self):
        selected_ranges = self.table_customers.selectedRanges()
        if not selected_ranges:
            self.table_history.setRowCount(0)
            return
            
        row = selected_ranges[0].topRow()
        customer_id = self.table_customers.item(row, 0).text()
        
        # Load transactions
        txs = database.get_customer_transactions(customer_id)
        
        self.table_history.setRowCount(0)
        for i, tx in enumerate(txs):
            self.table_history.insertRow(i)
            self.table_history.setItem(i, 0, QTableWidgetItem(str(tx['date'])))
            self.table_history.setItem(i, 1, QTableWidgetItem(str(tx['type'])))
            self.table_history.setItem(i, 2, QTableWidgetItem(f"{tx['amount']:.2f}"))
            self.table_history.setItem(i, 3, QTableWidgetItem(str(tx['notes'] or '')))
            
            for col in range(4):
                self.table_history.item(i, col).setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)
                
    def open_add_customer_dialog(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Add Customer")
        dialog_layout = QVBoxLayout(dialog)
        form = QFormLayout()
        
        txt_name = QLineEdit()
        txt_phone = QLineEdit()
        
        form.addRow("Customer Name:", txt_name)
        form.addRow("Phone Number:", txt_phone)
        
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
            phone = txt_phone.text().strip()
            if not name:
                QMessageBox.warning(dialog, "Warning", "Name is required!")
                return
            cid = database.add_customer(name, phone)
            if cid:
                QMessageBox.information(dialog, "Success", f"Customer '{name}' added successfully.")
                dialog.accept()
                self.load_customers()
            else:
                QMessageBox.warning(dialog, "Error", "Customer name already exists!")
                
        btn_save.clicked.connect(save)
        btn_cancel.clicked.connect(dialog.reject)
        
        dialog.exec()

    def open_payment_dialog(self):
        selected_ranges = self.table_customers.selectedRanges()
        if not selected_ranges:
            QMessageBox.warning(self, "Warning", "Please select a customer first.")
            return
            
        row = selected_ranges[0].topRow()
        customer_id = self.table_customers.item(row, 0).text()
        customer_name = self.table_customers.item(row, 1).text()
        current_credit = float(self.table_customers.item(row, 3).text())
        
        dialog = QDialog(self)
        dialog.setWindowTitle(f"Record Payment from {customer_name}")
        dialog_layout = QVBoxLayout(dialog)
        form = QFormLayout()
        
        lbl_info = QLabel(f"Current Credit Balance: Rs. {current_credit:.2f}")
        lbl_info.setStyleSheet("font-weight: bold; color: #94a3b8;")
        
        num_amount = QDoubleSpinBox()
        num_amount.setRange(1, 10000000)
        num_amount.setValue(min(current_credit, 1000.0))
        num_amount.setSingleStep(100)
        
        txt_notes = QLineEdit()
        txt_notes.setText("Cash received")
        
        form.addRow("", lbl_info)
        form.addRow("Amount Paid (Rs.):", num_amount)
        form.addRow("Notes:", txt_notes)
        
        dialog_layout.addLayout(form)
        
        buttons = QHBoxLayout()
        btn_save = QPushButton("Save")
        btn_save.setObjectName("PrimaryButton")
        btn_cancel = QPushButton("Cancel")
        buttons.addWidget(btn_save)
        buttons.addWidget(btn_cancel)
        dialog_layout.addLayout(buttons)
        
        def save():
            amount = num_amount.value()
            notes = txt_notes.text().strip()
            success, msg = database.record_customer_payment(customer_id, amount, notes)
            if success:
                QMessageBox.information(dialog, "Success", msg)
                dialog.accept()
                self.load_customers()
            else:
                QMessageBox.warning(dialog, "Error", msg)
                
        btn_save.clicked.connect(save)
        btn_cancel.clicked.connect(dialog.reject)
        
        dialog.exec()
