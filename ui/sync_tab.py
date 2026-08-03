from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
                             QLineEdit, QFileDialog, QMessageBox, QGroupBox, QFormLayout)
from PySide6.QtCore import Qt
import excel_sync
import firebase_sync
import os

class SyncTab(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.load_firebase_settings()
        
    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # Header
        header = QLabel("Excel & Firebase Synchronization")
        header.setStyleSheet("font-size: 24px; font-weight: bold; color: #f8fafc;")
        layout.addWidget(header)
        
        # Excel Operations Card
        grp_excel = QGroupBox("Excel Export / Import")
        grp_excel.setStyleSheet("""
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
        excel_layout = QVBoxLayout(grp_excel)
        excel_layout.setSpacing(15)
        
        lbl_excel_desc = QLabel("Export all inventory lists, worker salaries, customer credits, and sales logs to a styled multi-sheet Excel file, or bulk import initial configurations from an Excel sheet.")
        lbl_excel_desc.setWordWrap(True)
        lbl_excel_desc.setStyleSheet("color: #94a3b8;")
        excel_layout.addWidget(lbl_excel_desc)
        
        excel_buttons = QHBoxLayout()
        btn_export = QPushButton("Export to Excel (.xlsx)")
        btn_export.setObjectName("PrimaryButton")
        btn_export.clicked.connect(self.trigger_excel_export)
        
        btn_import = QPushButton("Import from Excel (.xlsx)")
        btn_import.clicked.connect(self.trigger_excel_import)
        
        excel_buttons.addWidget(btn_export)
        excel_buttons.addWidget(btn_import)
        excel_layout.addLayout(excel_buttons)
        layout.addWidget(grp_excel)
        
        # Firebase Operations Card
        grp_firebase = QGroupBox("Firebase Cloud Sync & Backup")
        grp_firebase.setStyleSheet("""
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
        firebase_layout = QVBoxLayout(grp_firebase)
        firebase_layout.setSpacing(15)
        
        form_fb = QFormLayout()
        form_fb.setSpacing(10)
        
        # Cred file selector
        cred_layout = QHBoxLayout()
        self.txt_cred_path = QLineEdit()
        self.txt_cred_path.setPlaceholderText("Select Firebase Credentials JSON file")
        btn_browse = QPushButton("Browse...")
        btn_browse.clicked.connect(self.browse_cred_file)
        cred_layout.addWidget(self.txt_cred_path)
        cred_layout.addWidget(btn_browse)
        
        self.txt_db_url = QLineEdit()
        self.txt_db_url.setPlaceholderText("https://your-firebase-db-url.firebaseio.com/")
        
        form_fb.addRow("Credentials JSON:", cred_layout)
        form_fb.addRow("Database URL:", self.txt_db_url)
        firebase_layout.addLayout(form_fb)
        
        fb_action_layout = QHBoxLayout()
        btn_save_config = QPushButton("Save Config")
        btn_save_config.clicked.connect(self.save_config)
        
        btn_test_conn = QPushButton("Test Connection")
        btn_test_conn.clicked.connect(self.test_connection)
        
        btn_backup = QPushButton("Backup Database to Cloud")
        btn_backup.setObjectName("PrimaryButton")
        btn_backup.clicked.connect(self.cloud_backup)
        
        btn_restore = QPushButton("Restore Database from Cloud")
        btn_restore.clicked.connect(self.cloud_restore)
        
        fb_action_layout.addWidget(btn_save_config)
        fb_action_layout.addWidget(btn_test_conn)
        fb_action_layout.addWidget(btn_backup)
        fb_action_layout.addWidget(btn_restore)
        firebase_layout.addLayout(fb_action_layout)
        
        layout.addWidget(grp_firebase)
        layout.addStretch()
        
        self.setLayout(layout)
        
    def load_firebase_settings(self):
        config = firebase_sync.load_firebase_config()
        if config:
            self.txt_cred_path.setText(config.get("cred_path", ""))
            self.txt_db_url.setText(config.get("db_url", ""))
            
    def browse_cred_file(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Select Firebase Service Account Credentials JSON", "", "JSON Files (*.json)")
        if file_path:
            self.txt_cred_path.setText(file_path)
            
    def save_config(self):
        cred_path = self.txt_cred_path.text().strip()
        db_url = self.txt_db_url.text().strip()
        if not cred_path or not db_url:
            QMessageBox.warning(self, "Warning", "Please fill in all Firebase connection settings.")
            return
        if not os.path.exists(cred_path):
            QMessageBox.warning(self, "Warning", "Credentials JSON file path does not exist.")
            return
            
        firebase_sync.save_firebase_config(cred_path, db_url)
        QMessageBox.information(self, "Success", "Firebase configuration details saved.")
        
    def test_connection(self):
        self.save_config()
        QMessageBox.information(self, "Status", "Testing connection to Firebase. Please wait...")
        success, msg = firebase_sync.test_firebase_connection()
        if success:
            QMessageBox.information(self, "Success", msg)
        else:
            QMessageBox.warning(self, "Connection Error", msg)
            
    def cloud_backup(self):
        success, msg = firebase_sync.backup_to_firebase()
        if success:
            QMessageBox.information(self, "Backup Status", msg)
        else:
            QMessageBox.warning(self, "Backup Error", msg)
            
    def cloud_restore(self):
        reply = QMessageBox.question(self, "Confirm Restore", 
                                     "Warning: Restoring from Firebase will completely overwrite your local database. Do you wish to proceed?", 
                                     QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply == QMessageBox.Yes:
            success, msg = firebase_sync.restore_from_firebase()
            if success:
                QMessageBox.information(self, "Restore Status", msg)
            else:
                QMessageBox.warning(self, "Restore Error", msg)
                
    def trigger_excel_export(self):
        file_path, _ = QFileDialog.getSaveFileName(self, "Export Database to Excel", "tejas_inventory.xlsx", "Excel Workbooks (*.xlsx)")
        if file_path:
            try:
                excel_sync.export_to_excel(file_path)
                QMessageBox.information(self, "Success", f"Database successfully exported to:\n{file_path}")
            except Exception as e:
                QMessageBox.warning(self, "Export Error", f"Failed to export to Excel:\n{str(e)}")

    def trigger_excel_import(self):
        reply = QMessageBox.question(self, "Confirm Reset & Import", 
                                     "Warning: Importing from Excel will delete your current SQLite database and replace it. Do you wish to proceed?",
                                     QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply == QMessageBox.Yes:
            file_path, _ = QFileDialog.getOpenFileName(self, "Import Database from Excel", "", "Excel Workbooks (*.xlsx)")
            if file_path:
                success, msg = excel_sync.import_from_excel(file_path)
                if success:
                    QMessageBox.information(self, "Success", msg)
                else:
                    QMessageBox.warning(self, "Import Error", msg)
