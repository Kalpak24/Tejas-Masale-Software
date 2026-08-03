from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, 
                             QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, 
                             QLineEdit, QMessageBox)
from PySide6.QtCore import Qt
import database

class LogsTab(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.refresh_logs()
        
    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Header Row
        header_layout = QHBoxLayout()
        header = QLabel("System Activity & Audit Logs")
        header.setStyleSheet("font-size: 24px; font-weight: bold; color: #f8fafc;")
        header_layout.addWidget(header)
        
        header_layout.addStretch()
        
        layout.addLayout(header_layout)
        
        # Filter row
        filter_layout = QHBoxLayout()
        filter_layout.setSpacing(15)
        
        filter_layout.addWidget(QLabel("Filter Category:"))
        self.combo_category = QComboBox()
        self.combo_category.addItems(["All", "SYSTEM", "LOCATIONS", "INVENTORY", "TRANSFERS", "SALES", "WORKERS", "CUSTOMERS", "SYNC"])
        self.combo_category.currentTextChanged.connect(self.load_filtered_logs)
        filter_layout.addWidget(self.combo_category)
        
        filter_layout.addWidget(QLabel("Search Details:"))
        self.txt_search = QLineEdit()
        self.txt_search.setPlaceholderText("Search actions or description...")
        self.txt_search.textChanged.connect(self.load_filtered_logs)
        filter_layout.addWidget(self.txt_search)
        
        btn_refresh = QPushButton("Refresh Logs")
        btn_refresh.clicked.connect(self.refresh_logs)
        filter_layout.addWidget(btn_refresh)
        
        layout.addLayout(filter_layout)
        
        # Logs Table
        # Columns: Timestamp, Category, Action, Details, Operator
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Timestamp", "Category", "Action", "Details", "Operator"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Interactive)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.Stretch) # Details column auto-stretch
        self.table.setColumnWidth(0, 150)
        self.table.setColumnWidth(1, 100)
        self.table.setColumnWidth(2, 150)
        self.table.setColumnWidth(4, 100)
        self.table.setStyleSheet("background-color: #1e293b; border: 1px solid #334155; border-radius: 8px;")
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        layout.addWidget(self.table)
        
        self.setLayout(layout)
        
    def refresh_logs(self):
        self.load_filtered_logs()
        
    def load_filtered_logs(self):
        self.table.setRowCount(0)
        rows = database.get_system_logs()
        
        cat_filter = self.combo_category.currentText()
        search_query = self.txt_search.text().strip().lower()
        
        filtered = []
        for r in rows:
            if cat_filter != "All" and r['category'] != cat_filter:
                continue
            if search_query:
                action_match = search_query in str(r['action']).lower()
                details_match = search_query in str(r['details']).lower()
                if not (action_match or details_match):
                    continue
            filtered.append(r)
            
        for i, row in enumerate(filtered):
            self.table.insertRow(i)
            self.table.setItem(i, 0, QTableWidgetItem(str(row['timestamp'])))
            self.table.setItem(i, 1, QTableWidgetItem(str(row['category'])))
            self.table.setItem(i, 2, QTableWidgetItem(str(row['action'])))
            self.table.setItem(i, 3, QTableWidgetItem(str(row['details'])))
            self.table.setItem(i, 4, QTableWidgetItem(str(row['operator'] or 'System')))
            
            # Read-only
            for col in range(5):
                self.table.item(i, col).setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)
