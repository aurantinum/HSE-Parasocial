from PyQt6.QtWidgets import QDialog, QVBoxLayout, QTextEdit, QLabel
from PyQt6.QtGui import QTextCursor
import ui.styles as styles

class LiveDataViewer(QDialog):
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Live Scrape Terminal")
        self.resize(650, 750)
        self.setStyleSheet(styles.GLOBAL_BG)
        
        layout = QVBoxLayout()
        
        header = QLabel("📡 Live Data Stream (Auto-Refreshes per video)")
        header.setStyleSheet(styles.SUBHEADER_TEXT)
        layout.addWidget(header)
        
        self.log_output = QTextEdit()
        self.log_output.setReadOnly(True)
        self.log_output.setStyleSheet(styles.TERMINAL_STYLE)
        layout.addWidget(self.log_output)
        
        self.setLayout(layout)

    def clear_data(self):
        self.log_output.clear()

    def append_data(self, persona_id: int, data: dict):
        html = f"""
        <div style='margin-bottom: 10px; padding: 10px;'>
            <b style='color: #2196F3; font-size: 14px;'>[Persona {persona_id}] Extracting Current Video Context...</b><br/><br/>
            <b style='color: #FF9800;'>👤 Creator:</b> {data.get('author', 'Unknown')}<br/>
            <b style='color: #FF9800;'>🎵 Music/Audio:</b> {data.get('music', 'Original Audio')}<br/>
            <b style='color: #FF9800;'>📝 Description:</b> {data.get('description', 'None')}<br/><br/>
            <b style='color: #FF9800;'>💬 Top 10 Comments:</b>
            <ul style='margin-top: 5px; margin-bottom: 5px; line-height: 1.4;'>
        """
        
        comments = data.get('comments', [])
        if not comments:
            html += "<li><i>No comments found or comments are disabled.</i></li>"
        else:
            for i, c in enumerate(comments): 
                html += f"<li><b>#{i+1}:</b> {c}</li>"
                
        html += "</ul></div>"
        
        self.log_output.insertHtml(html)
        self.log_output.moveCursor(QTextCursor.MoveOperation.Start)