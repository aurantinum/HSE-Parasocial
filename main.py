import sys
from PyQt6.QtWidgets import QApplication, QMainWindow, QStackedWidget
from database.db_manager import DBManager
from ui.views.persona_hub import PersonaHub
from ui.views.persona_profile import PersonaProfile

class MainWindow(QMainWindow):
    """
    Main application window acting as the central router.
    Initializes the database and manages navigation between views.
    """
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PersonaScroller - Research Dashboard")
        self.resize(850, 650)
        
        self.db_manager = DBManager()
        self.stacked_widget = QStackedWidget()
        self.setCentralWidget(self.stacked_widget)
        self.init_views()
        
    def init_views(self):
        self.hub_view = PersonaHub(self.db_manager, self.show_profile_view)
        self.profile_view = PersonaProfile(self.db_manager, self.show_hub_view)
        
        self.stacked_widget.addWidget(self.hub_view)
        self.stacked_widget.addWidget(self.profile_view)
        self.show_hub_view()
        
    def show_hub_view(self):
        self.hub_view.load_personas()
        self.stacked_widget.setCurrentWidget(self.hub_view)
        
    def show_profile_view(self, persona=None):
        if persona:
            self.profile_view.load_persona_data(persona)
        else:
            self.profile_view.clear_fields()
            
        self.stacked_widget.setCurrentWidget(self.profile_view)

    def closeEvent(self, event):
        """Intercepts the 'X' button to guarantee all Nodriver browsers are closed."""
        if hasattr(self, 'hub_view'):
            self.hub_view.shutdown_all_workers()
        event.accept()

def main():
    app = QApplication(sys.argv)
    
    app.setStyleSheet("QMainWindow { background-color: #121212; }")
    
    window = MainWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()