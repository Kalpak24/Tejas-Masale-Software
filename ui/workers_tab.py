from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget, 
                             QTableWidgetItem, QHeaderView, QPushButton, QDialog, QFormLayout, 
                             QLineEdit, QDoubleSpinBox, QComboBox, QMessageBox)
from PySide6.QtCore import Qt
import database

class WorkersTab(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.load_workers()
        
    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Header Row
        header_layout = QHBoxLayout()
        header = QLabel("Worker Salary & Credit Management")
        header.setStyleSheet("font-size: 24px; font-weight: bold; color: #f8fafc;")
        header_layout.addWidget(header)
        
        btn_add_worker = QPushButton("Add New Worker")
        btn_add_worker.setObjectName("PrimaryButton")
        btn_add_worker.clicked.connect(self.open_add_worker_dialog)
        header_layout.addStretch()
        header_layout.addWidget(btn_add_worker)
        layout.addLayout(header_layout)
        
        # Workers List Table
        self.table_workers = QTableWidget()
        self.table_workers.setColumnCount(5)
        self.table_workers.setHorizontalHeaderLabels(["ID", "Name", "Phone", "Monthly Salary Rate (Rs.)", "Current Balance (Rs.)"])
        self.table_workers.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table_workers.setStyleSheet("background-color: #1e293b; border: 1px solid #334155; border-radius: 8px;")
        self.table_workers.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table_workers.setColumnHidden(0, True)
        self.table_workers.itemSelectionChanged.connect(self.worker_selected)
        layout.addWidget(self.table_workers)
        
        # Action Buttons Row
        actions_layout = QHBoxLayout()
        actions_layout.setSpacing(15)
        
        btn_salary_credit = QPushButton("Add Earned Salary")
        btn_salary_credit.clicked.connect(lambda: self.open_transaction_dialog("Salary Credit"))
        
        btn_payout = QPushButton("Record Payout (Salary Paid)")
        btn_payout.clicked.connect(lambda: self.open_transaction_dialog("Payout"))
        
        btn_advance = QPushButton("Give Advance (Credit)")
        btn_advance.clicked.connect(lambda: self.open_transaction_dialog("Advance"))
        
        actions_layout.addWidget(btn_salary_credit)
        actions_layout.addWidget(btn_payout)
        actions_layout.addWidget(btn_advance)
        actions_layout.addStretch()
        layout.addLayout(actions_layout)
        
        # Transaction History Header
        history_header = QLabel("Worker Transaction History")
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
        
    def load_workers(self):
        self.table_workers.blockSignals(True)
        self.table_workers.setRowCount(0)
        workers = database.get_workers()
        for i, w in enumerate(workers):
            self.table_workers.insertRow(i)
            self.table_workers.setItem(i, 0, QTableWidgetItem(w['id']))
            self.table_workers.setItem(i, 1, QTableWidgetItem(w['name']))
            self.table_workers.setItem(i, 2, QTableWidgetItem(w['phone'] or 'N/A'))
            self.table_workers.setItem(i, 3, QTableWidgetItem(f"{w['salary_rate']:.2f}"))
            
            # Show balance status: positive means we owe worker, negative means worker took advance
            bal = w['salary_balance']
            bal_str = f"Rs. {bal:.2f}"
            if bal > 0:
                bal_str += " (Owed)"
            elif bal < 0:
                bal_str += " (Advance)"
                
            self.table_workers.setItem(i, 4, QTableWidgetItem(bal_str))
            
            # Make read-only
            for col in range(5):
                self.table_workers.item(i, col).setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)
        self.table_workers.blockSignals(False)
        self.table_history.setRowCount(0)
        
    def worker_selected(self):
        selected_ranges = self.table_workers.selectedRanges()
        if not selected_ranges:
            self.table_history.setRowCount(0)
            return
            
        row = selected_ranges[0].topRow()
        worker_id = self.table_workers.item(row, 0).text()
        
        # Load worker transaction history
        txs = database.get_worker_transactions(worker_id)
        
        self.table_history.setRowCount(0)
        for i, tx in enumerate(txs):
            self.table_history.insertRow(i)
            self.table_history.setItem(i, 0, QTableWidgetItem(str(tx['date'])))
            self.table_history.setItem(i, 1, QTableWidgetItem(str(tx['type'])))
            self.table_history.setItem(i, 2, QTableWidgetItem(f"{tx['amount']:.2f}"))
            self.table_history.setItem(i, 3, QTableWidgetItem(str(tx['notes'] or '')))
            
            for col in range(4):
                self.table_history.item(i, col).setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)
                
    def open_add_worker_dialog(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Add Worker")
        dialog_layout = QVBoxLayout(dialog)
        form = QFormLayout()
        
        txt_name = QLineEdit()
        txt_phone = QLineEdit()
        num_rate = QDoubleSpinBox()
        num_rate.setRange(0, 1000000)
        num_rate.setSingleStep(1000)
        num_rate.setValue(15000)
        
        form.addRow("Worker Name:", txt_name)
        form.addRow("Phone Number:", txt_phone)
        form.addRow("Salary Rate (Monthly):", num_rate)
        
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
            rate = num_rate.value()
            if not name:
                QMessageBox.warning(dialog, "Warning", "Name is required!")
                return
            wid = database.add_worker(name, phone, rate)
            if wid:
                QMessageBox.information(dialog, "Success", f"Worker '{name}' added successfully.")
                dialog.accept()
                self.load_workers()
            else:
                QMessageBox.warning(dialog, "Error", "Worker name already exists!")
                
        btn_save.clicked.connect(save)
        btn_cancel.clicked.connect(dialog.reject)
        
        dialog.exec()

    def open_transaction_dialog(self, tx_type):
        selected_ranges = self.table_workers.selectedRanges()
        if not selected_ranges:
            QMessageBox.warning(self, "Warning", "Please select a worker first.")
            return
            
        row = selected_ranges[0].topRow()
        worker_id = self.table_workers.item(row, 0).text()
        worker_name = self.table_workers.item(row, 1).text()
        
        dialog = QDialog(self)
        dialog.setWindowTitle(f"Record {tx_type} for {worker_name}")
        dialog_layout = QVBoxLayout(dialog)
        form = QFormLayout()
        
        num_amount = QDoubleSpinBox()
        num_amount.setRange(1, 1000000)
        num_amount.setSingleStep(100)
        
        txt_notes = QLineEdit()
        if tx_type == "Salary Credit":
            txt_notes.setText("Monthly salary credit")
        elif tx_type == "Payout":
            txt_notes.setText("Salary payment made")
        elif tx_type == "Advance":
            txt_notes.setText("Advance credit given")
            
        form.addRow("Amount (Rs.):", num_amount)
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
            success, msg = database.record_worker_transaction(worker_id, tx_type, amount, notes)
            if success:
                QMessageBox.information(dialog, "Success", msg)
                dialog.accept()
                self.load_workers()
            else:
                QMessageBox.warning(dialog, "Error", msg)
                
        btn_save.clicked.connect(save)
        btn_cancel.clicked.connect(dialog.reject)
        
        dialog.exec()
