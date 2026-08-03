import sys
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QHBoxLayout, 
                             QVBoxLayout, QPushButton, QStackedWidget, QLabel, QFrame)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QIcon

from ui.styles import QSS_STYLE
from ui.dashboard_tab import DashboardTab
from ui.inventory_tab import InventoryTab
from ui.transfer_tab import TransferTab
from ui.workers_tab import WorkersTab
from ui.customers_tab import CustomersTab
from ui.locations_tab import LocationsTab
from ui.sync_tab import SyncTab
from ui.logs_tab import LogsTab

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Tejas Masale ERP - Inventory Management System")
        self.resize(1100, 750)
        self.init_ui()
        
    def init_ui(self):
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout: Horizontal (Sidebar + Content Area)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Sidebar Frame
        self.sidebar = QFrame()
        self.sidebar.setObjectName("SidebarFrame")
        self.sidebar.setFixedWidth(240)
        sidebar_layout = QVBoxLayout(self.sidebar)
        sidebar_layout.setContentsMargins(15, 25, 15, 25)
        sidebar_layout.setSpacing(10)
        
        # App Title / Brand
        lbl_brand = QLabel("TEJAS MASALE")
        lbl_brand.setStyleSheet("font-size: 20px; font-weight: bold; color: #f97316; margin-bottom: 20px; text-align: center;")
        lbl_brand.setAlignment(Qt.AlignCenter)
        sidebar_layout.addWidget(lbl_brand)
        
        # Nav Buttons list
        self.nav_buttons = []
        self.tabs = [
            ("Dashboard", DashboardTab()),
            ("Inventory Stock", InventoryTab()),
            ("Transfer & Sales", TransferTab()),
            ("Manage Locations", LocationsTab()),
            ("Worker Salary", WorkersTab()),
            ("Customer Credits", CustomersTab()),
            ("Data Sync & Backup", SyncTab()),
            ("Activity Logs", LogsTab())
        ]
        
        # Content Stacked Widget
        self.content_stack = QStackedWidget()
        
        for idx, (name, tab_widget) in enumerate(self.tabs):
            # Create Nav Button
            btn = QPushButton(name)
            btn.setObjectName("NavButton")
            btn.setCheckable(True)
            btn.setAutoExclusive(True)
            btn.clicked.connect(self.make_switch_tab_callback(idx))
            
            sidebar_layout.addWidget(btn)
            self.nav_buttons.append(btn)
            
            # Add to stack
            self.content_stack.addWidget(tab_widget)
            
        # Select first tab by default
        self.nav_buttons[0].setChecked(True)
        
        sidebar_layout.addStretch()
        
        # Footer in Sidebar
        lbl_footer = QLabel("ERP System v1.0\nOffline-First Active")
        lbl_footer.setStyleSheet("font-size: 11px; color: #64748b; text-align: center;")
        lbl_footer.setAlignment(Qt.AlignCenter)
        sidebar_layout.addWidget(lbl_footer)
        
        # Assemble Main Window
        main_layout.addWidget(self.sidebar)
        main_layout.addWidget(self.content_stack)
        
    def make_switch_tab_callback(self, idx):
        def callback():
            self.content_stack.setCurrentIndex(idx)
            # Trigger custom refresh methods on the selected tab
            selected_tab = self.tabs[idx][1]
            
            if hasattr(selected_tab, "refresh_data"):
                selected_tab.refresh_data()
            elif hasattr(selected_tab, "load_inventory"):
                selected_tab.load_inventory()
            elif hasattr(selected_tab, "load_dropdowns"):
                selected_tab.load_dropdowns()
            elif hasattr(selected_tab, "load_locations"):
                selected_tab.load_locations()
            elif hasattr(selected_tab, "load_workers"):
                selected_tab.load_workers()
            elif hasattr(selected_tab, "load_customers"):
                selected_tab.load_customers()
            elif hasattr(selected_tab, "load_firebase_settings"):
                selected_tab.load_firebase_settings()
            elif hasattr(selected_tab, "refresh_logs"):
                selected_tab.refresh_logs()
                
        return callback

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # Load style sheet
    app.setStyleSheet(QSS_STYLE)
    
    window = MainWindow()
    window.showMaximized()
    sys.exit(app.exec())
