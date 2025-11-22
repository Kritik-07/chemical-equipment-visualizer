import sys
import os
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QLabel, QLineEdit, QPushButton, QTabWidget, QFileDialog, 
                             QTableWidget, QTableWidgetItem, QMessageBox, QDialog)
from PyQt5.QtCore import Qt
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from api_client import APIClient

class LoginDialog(QDialog):
    def __init__(self, api_client):
        super().__init__()
        self.api_client = api_client
        self.setWindowTitle("Login")
        self.setGeometry(300, 300, 300, 150)
        
        layout = QVBoxLayout()
        
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Username")
        layout.addWidget(self.username_input)
        
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password")
        self.password_input.setEchoMode(QLineEdit.Password)
        layout.addWidget(self.password_input)
        
        self.login_btn = QPushButton("Login")
        self.login_btn.clicked.connect(self.handle_login)
        layout.addWidget(self.login_btn)
        
        self.setLayout(layout)

    def handle_login(self):
        username = self.username_input.text()
        password = self.password_input.text()
        
        if self.api_client.login(username, password):
            self.accept()
        else:
            QMessageBox.warning(self, "Error", "Invalid credentials")

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.api_client = APIClient()
        
        if not self.show_login():
            sys.exit(0)

        self.setWindowTitle("Chemical Equipment Visualizer")
        self.setGeometry(100, 100, 1000, 800)
        
        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)
        
        self.dashboard_tab = QWidget()
        self.upload_tab = QWidget()
        self.history_tab = QWidget()
        
        self.tabs.addTab(self.upload_tab, "Upload")
        self.tabs.addTab(self.dashboard_tab, "Dashboard")
        self.tabs.addTab(self.history_tab, "History")
        
        self.setup_upload_tab()
        self.setup_dashboard_tab()
        self.setup_history_tab()
        
        self.tabs.currentChanged.connect(self.on_tab_change)

    def show_login(self):
        dialog = LoginDialog(self.api_client)
        return dialog.exec_() == QDialog.Accepted

    def setup_upload_tab(self):
        layout = QVBoxLayout()
        
        self.file_label = QLabel("No file selected")
        layout.addWidget(self.file_label)
        
        btn_select = QPushButton("Select CSV")
        btn_select.clicked.connect(self.select_file)
        layout.addWidget(btn_select)
        
        btn_upload = QPushButton("Upload")
        btn_upload.clicked.connect(self.upload_file)
        layout.addWidget(btn_upload)
        
        self.upload_tab.setLayout(layout)

    def select_file(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Open CSV", "", "CSV Files (*.csv)")
        if file_path:
            self.file_path = file_path
            self.file_label.setText(file_path)

    def upload_file(self):
        if hasattr(self, 'file_path'):
            try:
                response = self.api_client.upload_file(self.file_path)
                if response.status_code == 201:
                    data = response.json()
                    self.current_dataset_id = data['id']
                    QMessageBox.information(self, "Success", "File uploaded successfully!")
                    self.load_dashboard(self.current_dataset_id)
                    self.tabs.setCurrentWidget(self.dashboard_tab)
                else:
                    QMessageBox.warning(self, "Error", f"Upload failed: {response.text}")
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))

    def setup_dashboard_tab(self):
        self.dashboard_layout = QVBoxLayout()
        self.dashboard_tab.setLayout(self.dashboard_layout)
        self.dashboard_label = QLabel("Upload a file to see statistics")
        self.dashboard_layout.addWidget(self.dashboard_label)

    def load_dashboard(self, dataset_id):
        # Clear previous layout
        for i in reversed(range(self.dashboard_layout.count())): 
            self.dashboard_layout.itemAt(i).widget().setParent(None)

        try:
            summary = self.api_client.get_summary(dataset_id)
            
            stats_label = QLabel(f"Total Count: {summary['total_count']}\n"
                                 f"Avg Flowrate: {summary['averages']['flowrate']:.2f}\n"
                                 f"Avg Pressure: {summary['averages']['pressure']:.2f}\n"
                                 f"Avg Temperature: {summary['averages']['temperature']:.2f}")
            self.dashboard_layout.addWidget(stats_label)
            
            # Chart
            figure = plt.figure(figsize=(5, 4))
            ax = figure.add_subplot(111)
            types = [item['equipment_type'] for item in summary['type_distribution']]
            counts = [item['count'] for item in summary['type_distribution']]
            ax.bar(types, counts)
            ax.set_title("Equipment Type Distribution")
            
            canvas = FigureCanvas(figure)
            self.dashboard_layout.addWidget(canvas)
            
        except Exception as e:
            self.dashboard_layout.addWidget(QLabel(f"Error loading dashboard: {str(e)}"))

    def setup_history_tab(self):
        layout = QVBoxLayout()
        self.history_table = QTableWidget()
        self.history_table.setColumnCount(3)
        self.history_table.setHorizontalHeaderLabels(["Filename", "Date", "User"])
        layout.addWidget(self.history_table)
        
        btn_refresh = QPushButton("Refresh")
        btn_refresh.clicked.connect(self.load_history)
        layout.addWidget(btn_refresh)
        
        self.history_tab.setLayout(layout)

    def load_history(self):
        try:
            history = self.api_client.get_history()
            self.history_table.setRowCount(len(history))
            for i, item in enumerate(history):
                self.history_table.setItem(i, 0, QTableWidgetItem(item['filename']))
                self.history_table.setItem(i, 1, QTableWidgetItem(item['upload_date']))
                self.history_table.setItem(i, 2, QTableWidgetItem(str(item['user'])))
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Failed to load history: {str(e)}")

    def on_tab_change(self, index):
        if index == 2: # History tab
            self.load_history()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
