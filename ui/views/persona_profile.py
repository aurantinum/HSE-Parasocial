import json
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QFormLayout, QLineEdit, 
                             QTextEdit, QCheckBox, QPushButton, QHBoxLayout, 
                             QMessageBox, QTabWidget, QSpinBox, QComboBox)
from database.db_manager import DBManager
from database.models import Persona
import ui.styles as styles

class PersonaProfile(QWidget):
    
    def __init__(self, db_manager: DBManager, navigate_to_hub_cb):
        super().__init__()
        self.db_manager = db_manager
        self.navigate_to_hub_cb = navigate_to_hub_cb
        self.current_editing_id = None
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet(styles.TAB_STYLE)
        
        self.tabs.addTab(self.create_identity_tab(), "Identity & AI")
        self.tabs.addTab(self.create_automation_tab(), "Stealth & Automation")
        self.tabs.addTab(self.create_platforms_tab(), "Target Platforms")
        layout.addWidget(self.tabs)
        
        btn_layout = QHBoxLayout()
        self.btn_save = QPushButton("Save Persona")
        self.btn_save.setStyleSheet(styles.BTN_SUCCESS)
        self.btn_save.clicked.connect(self.save_persona)
        
        self.btn_cancel = QPushButton("Cancel")
        self.btn_cancel.setStyleSheet(styles.BTN_DANGER)
        self.btn_cancel.clicked.connect(self.navigate_to_hub_cb)
        
        btn_layout.addWidget(self.btn_save)
        btn_layout.addWidget(self.btn_cancel)
        layout.addLayout(btn_layout)
        
        self.setStyleSheet(styles.GLOBAL_BG)
        self.setLayout(layout)

    def create_identity_tab(self) -> QWidget:
        widget = QWidget()
        layout = QFormLayout()
        
        self.name_input = QLineEdit()
        self.name_input.setStyleSheet(styles.INPUT_STYLE)
        
        self.description_input = QTextEdit()
        self.description_input.setStyleSheet(styles.INPUT_STYLE)
        
        self.system_prompt_input = QTextEdit()
        self.system_prompt_input.setStyleSheet(styles.INPUT_STYLE)
        
        self.keyword_file_input = QLineEdit()
        self.keyword_file_input.setStyleSheet(styles.INPUT_STYLE)
        
        layout.addRow("Persona Name:", self.name_input)
        layout.addRow("Static Description:", self.description_input)
        layout.addRow("AI System Prompt:", self.system_prompt_input)
        layout.addRow("Keyword File Path:", self.keyword_file_input)
        widget.setLayout(layout)
        return widget

    def create_automation_tab(self) -> QWidget:
        widget = QWidget()
        layout = QFormLayout()
        
        self.proxy_input = QLineEdit()
        self.proxy_input.setStyleSheet(styles.INPUT_STYLE)
        
        self.user_agent_combo = QComboBox()
        self.user_agent_combo.addItems(["Default Playwright", "Windows Chrome", "Mac Safari", "Mobile iOS"])
        self.user_agent_combo.setStyleSheet(styles.INPUT_STYLE)
        
        self.scroll_speed_spin = QSpinBox()
        self.scroll_speed_spin.setRange(1, 10)
        self.scroll_speed_spin.setValue(5)
        self.scroll_speed_spin.setStyleSheet(styles.INPUT_STYLE)
        
        self.cb_headless = QCheckBox("Run in Background (Headless Browser)")
        self.cb_headless.setStyleSheet(styles.CHECKBOX_STYLE)
        
        layout.addRow("Proxy String:", self.proxy_input)
        layout.addRow("User-Agent:", self.user_agent_combo)
        layout.addRow("Jitter/Speed Factor (1-10):", self.scroll_speed_spin)
        layout.addRow("", self.cb_headless)
        widget.setLayout(layout)
        return widget

    def create_platforms_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout()
        self.cb_tiktok = QCheckBox("TikTok")
        self.cb_ig = QCheckBox("Instagram Reels")
        self.cb_yt = QCheckBox("YouTube Shorts")
        
        for cb in [self.cb_tiktok, self.cb_ig, self.cb_yt]:
            cb.setStyleSheet(styles.CHECKBOX_STYLE)
            layout.addWidget(cb)
            
        layout.addStretch()
        widget.setLayout(layout)
        return widget

    def load_persona_data(self, persona: Persona):
        self.current_editing_id = persona.id
        self.name_input.setText(persona.name)
        self.description_input.setText(persona.static_description)
        self.keyword_file_input.setText(persona.keyword_file_path)
        
        advanced = persona.get_advanced_settings()
        self.system_prompt_input.setText(advanced.get("custom_system_prompt", ""))
        self.proxy_input.setText(advanced.get("proxy", ""))
        self.user_agent_combo.setCurrentText(advanced.get("user_agent_profile", "Default Playwright"))
        self.scroll_speed_spin.setValue(advanced.get("scroll_speed", 5))
        self.cb_headless.setChecked(advanced.get("headless", False))
        
        platforms = persona.get_platforms()
        self.cb_tiktok.setChecked("TikTok" in platforms)
        self.cb_ig.setChecked("Instagram" in platforms)
        self.cb_yt.setChecked("YouTube" in platforms)

    def save_persona(self):
        persona_name = self.name_input.text().strip()
        if not persona_name:
            QMessageBox.warning(self, "Validation Error", "Please enter a Persona Name before saving.")
            return

        advanced = {
            "proxy": self.proxy_input.text(),
            "user_agent_profile": self.user_agent_combo.currentText(),
            "scroll_speed": self.scroll_speed_spin.value(),
            "custom_system_prompt": self.system_prompt_input.toPlainText(),
            "headless": self.cb_headless.isChecked()
        }
        
        platforms = []
        if self.cb_tiktok.isChecked(): platforms.append("TikTok")
        if self.cb_ig.isChecked(): platforms.append("Instagram")
        if self.cb_yt.isChecked(): platforms.append("YouTube")
        
        persona = Persona(
            id=self.current_editing_id,
            name=persona_name,
            platform_credentials=json.dumps({}),
            static_description=self.description_input.toPlainText(),
            keyword_file_path=self.keyword_file_input.text(),
            target_platforms=json.dumps(platforms),
            advanced_settings=json.dumps(advanced)
        )
        
        if self.current_editing_id:
            existing = [p for p in self.db_manager.get_all_personas() if p.id == self.current_editing_id][0]
            persona.is_active = existing.is_active
            self.db_manager.update_persona(persona)
        else:
            self.db_manager.add_persona(persona)
            
        self.clear_fields()
        self.navigate_to_hub_cb()

    def clear_fields(self):
        self.current_editing_id = None
        self.name_input.clear()
        self.description_input.clear()
        self.system_prompt_input.clear()
        self.keyword_file_input.clear()
        self.proxy_input.clear()
        self.scroll_speed_spin.setValue(5)
        self.user_agent_combo.setCurrentIndex(0)
        self.cb_headless.setChecked(False)
        self.cb_tiktok.setChecked(False)
        self.cb_ig.setChecked(False)
        self.cb_yt.setChecked(False)