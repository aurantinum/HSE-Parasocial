from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                             QLabel, QFileDialog, QMessageBox, QDialog, QTableWidget, 
                             QTableWidgetItem, QHeaderView, QAbstractItemView, QComboBox)
from PyQt6.QtCore import Qt
from database.db_manager import DBManager
from core.orchestrator import BotWorker
from ui.views.live_data_viewer import LiveDataViewer
import ui.styles as styles

class DatabaseSettingsDialog(QDialog):
    def __init__(self, db_manager: DBManager, parent=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self.setWindowTitle("Database Settings")
        self.setStyleSheet(styles.DIALOG_BG)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        
        self.btn_export = QPushButton("Export DB")
        self.btn_export.setStyleSheet(styles.BTN_BASE)
        self.btn_export.clicked.connect(self.export_database)
        
        self.btn_import = QPushButton("Import DB")
        self.btn_import.setStyleSheet(styles.BTN_BASE)
        self.btn_import.clicked.connect(self.import_database)
        
        layout.addWidget(self.btn_export)
        layout.addWidget(self.btn_import)
        self.setLayout(layout)

    def export_database(self):
        file_path, _ = QFileDialog.getSaveFileName(self, "Export Database", "exports/persona_scroller.db", "SQLite DB (*.db)")
        if file_path:
            self.db_manager.export_db(file_path)
            QMessageBox.information(self, "Success", "Database exported successfully.")
            self.accept()

    def import_database(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Import Database", "", "SQLite DB (*.db)")
        if file_path:
            self.db_manager.import_db(file_path)
            QMessageBox.information(self, "Success", "Database imported successfully.")
            self.accept()

class PersonaHub(QWidget):
    
    def __init__(self, db_manager: DBManager, navigate_to_profile_cb):
        super().__init__()
        self.db_manager = db_manager
        self.navigate_to_profile_cb = navigate_to_profile_cb
        self.current_personas = []
        self.active_workers = {} 
        self.live_data_window = LiveDataViewer(self)
        self.init_ui()
        self.load_personas()
        
    def init_ui(self):
        layout = QVBoxLayout()
        
        header_layout = QHBoxLayout()
        header = QLabel("Persona Hub & Live Monitor")
        header.setStyleSheet(styles.HEADER_TEXT)
        
        self.btn_open_data = QPushButton("📊 View Scrape Stream")
        self.btn_open_data.setStyleSheet(styles.BTN_PRIMARY)
        self.btn_open_data.clicked.connect(self.live_data_window.show)
        
        self.btn_db_settings = QPushButton("⚙ DB Settings")
        self.btn_db_settings.setStyleSheet(styles.BTN_DARK)
        self.btn_db_settings.clicked.connect(self.open_db_settings)
        
        header_layout.addWidget(header)
        header_layout.addStretch()
        header_layout.addWidget(self.btn_open_data)
        header_layout.addWidget(self.btn_db_settings)
        layout.addLayout(header_layout)
        
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["ID", "Name", "Targets", "Status", "What it's doing"])
        self.table.setStyleSheet(styles.TABLE_STYLE)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setColumnWidth(0, 50)
        self.table.setColumnWidth(1, 150)
        self.table.setColumnWidth(2, 180)
        self.table.setColumnWidth(3, 100)
        self.table.itemSelectionChanged.connect(self.on_selection_changed)
        layout.addWidget(self.table)
        
        action_layout = QHBoxLayout()
        
        self.mode_combo = QComboBox()
        self.mode_combo.addItems(["Mode: Auto-Scroll", "Mode: Manual Setup"])
        self.mode_combo.setStyleSheet(styles.COMBO_STYLE)
        
        self.btn_activate = QPushButton("Activate")
        self.btn_activate.setStyleSheet(styles.BTN_SUCCESS)
        self.btn_activate.clicked.connect(self.activate_persona)
        
        self.btn_deactivate = QPushButton("Deactivate")
        self.btn_deactivate.setStyleSheet(styles.BTN_DANGER)
        self.btn_deactivate.clicked.connect(self.deactivate_persona)
        
        self.btn_edit = QPushButton("Edit/Manage")
        self.btn_edit.setStyleSheet(styles.BTN_BASE)
        self.btn_edit.clicked.connect(self.edit_persona)
        
        self.btn_remove = QPushButton("Remove")
        self.btn_remove.setStyleSheet(styles.BTN_BASE)
        self.btn_remove.clicked.connect(self.remove_persona)
        
        bottom_layout = QHBoxLayout()
        self.btn_new = QPushButton("+ Create New Persona")
        self.btn_new.setStyleSheet(styles.BTN_CREATE)
        self.btn_new.clicked.connect(lambda: self.navigate_to_profile_cb(None))
        
        action_layout.addWidget(self.mode_combo)
        for btn in [self.btn_activate, self.btn_deactivate, self.btn_edit, self.btn_remove]:
            if btn != self.mode_combo:
                btn.setEnabled(False)
            action_layout.addWidget(btn)
            
        layout.addLayout(action_layout)
        layout.addSpacing(10)
        layout.addWidget(self.btn_new)
        
        self.setLayout(layout)
        self.setStyleSheet(styles.GLOBAL_BG)

    def open_db_settings(self):
        dialog = DatabaseSettingsDialog(self.db_manager, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_personas()

    def load_personas(self):
        self.table.setRowCount(0)
        self.current_personas = self.db_manager.get_all_personas()
        
        for row, p in enumerate(self.current_personas):
            self.table.insertRow(row)
            display_name = p.name if p.name else "Unnamed"
            status = "🟢 ACTIVE" if p.is_active else "⚪ INACTIVE"
            platforms = ", ".join(p.get_platforms())
            
            item_id = QTableWidgetItem(str(p.id))
            item_id.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            item_name = QTableWidgetItem(display_name)
            item_targets = QTableWidgetItem(platforms)
            item_status = QTableWidgetItem(status)
            item_status.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
            action_text = "Idle"
            if p.id in self.active_workers:
                action_text = "Running..."
                
            item_action = QTableWidgetItem(action_text)
            
            self.table.setItem(row, 0, item_id)
            self.table.setItem(row, 1, item_name)
            self.table.setItem(row, 2, item_targets)
            self.table.setItem(row, 3, item_status)
            self.table.setItem(row, 4, item_action)
            
        self.on_selection_changed()

    def update_live_status(self, persona_id: int, status_message: str):
        for row in range(self.table.rowCount()):
            if self.table.item(row, 0).text() == str(persona_id):
                self.table.item(row, 4).setText(status_message)
                break

    def on_selection_changed(self):
        has_selection = len(self.table.selectedItems()) > 0
        self.btn_activate.setEnabled(has_selection)
        self.btn_deactivate.setEnabled(has_selection)
        self.btn_edit.setEnabled(has_selection)
        self.btn_remove.setEnabled(has_selection)

    def get_selected_persona(self):
        row = self.table.currentRow()
        if row >= 0 and row < len(self.current_personas):
            return self.current_personas[row]
        return None

    def activate_persona(self):
        persona = self.get_selected_persona()
        if persona and persona.id not in self.active_workers:
            mode = "setup" if "Setup" in self.mode_combo.currentText() else "scroll"
            self.db_manager.update_persona_status(persona.id, True)
            
            worker = BotWorker(persona, mode)
            worker.status_update.connect(self.update_live_status)
            worker.bot_finished.connect(self.handle_bot_finished)
            
            self.active_workers[persona.id] = worker
            worker.start()
            self.load_personas()

    def deactivate_persona(self):
        persona = self.get_selected_persona()
        if persona:
            if persona.id in self.active_workers:
                worker = self.active_workers[persona.id]
                worker.stop() 

    def handle_bot_finished(self, persona_id: int):
        self.db_manager.update_persona_status(persona_id, False)
        if persona_id in self.active_workers:
            worker = self.active_workers.pop(persona_id)
            worker.wait() 
        self.load_personas()

    def shutdown_all_workers(self):
        for persona_id, worker in list(self.active_workers.items()):
            self.db_manager.update_persona_status(persona_id, False)
            worker.stop()
            worker.wait() 
        self.active_workers.clear()

    def remove_persona(self):
        persona = self.get_selected_persona()
        if persona:
            reply = QMessageBox.question(self, 'Confirm Deletion', 
                                         f"Are you sure you want to remove '{persona.name}'?",
                                         QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            if reply == QMessageBox.StandardButton.Yes:
                if persona.id in self.active_workers:
                    worker = self.active_workers[persona.id]
                    worker.stop()
                    worker.wait()
                    del self.active_workers[persona.id]
                self.db_manager.delete_persona(persona.id)
                self.load_personas()

    def edit_persona(self):
        persona = self.get_selected_persona()
        if persona:
            self.navigate_to_profile_cb(persona)