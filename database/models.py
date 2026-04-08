import json
from dataclasses import dataclass, field
from typing import Optional, Dict, List

@dataclass
class Persona:
    """Stores the foundational identity, settings, and evolving state of a research subject."""
    id: Optional[int] = None
    name: str = "" # Display name for UI organization
    platform_credentials: str = "{}" # Stored as JSON string (Username, Password, Email, Email_Password)
    static_description: str = "" # Original text defining personality
    current_memory: str = "" # Dynamic text block updated after sessions
    keyword_file_path: str = "" # Path to whitelist/blacklist txt
    target_platforms: str = "[]" # Stored as JSON string list (TikTok, IG, YT)
    advanced_settings: str = "{}" # Stored as JSON string (Proxies, User-Agents, etc.)
    is_active: bool = False # Toggles if the orchestrator should run this persona

    def get_credentials(self) -> Dict[str, str]:
        """Returns credentials as a parsed dictionary."""
        return json.loads(self.platform_credentials)

    def get_platforms(self) -> List[str]:
        """Returns target platforms as a parsed list."""
        return json.loads(self.target_platforms)
        
    def get_advanced_settings(self) -> Dict[str, str]:
        """Returns advanced automation settings as a parsed dictionary."""
        return json.loads(self.advanced_settings)

@dataclass
class Session:
    """Groups the 100-video watch blocks and qualitative reflections."""
    id: Optional[int] = None
    persona_id: int = 0
    platform_target: str = ""
    start_time: str = ""
    end_time: str = ""
    diary_entry: str = ""
    algorithm_drift_score: float = 0.0

@dataclass
class VideoLog:
    """Granular data for individual video encounters."""
    id: Optional[int] = None
    session_id: int = 0
    video_url: str = ""
    creator_id: str = ""
    classification: str = "" # Meme vs Talking Head
    transcript: str = ""
    dwell_time: float = 0.0
    total_duration: float = 0.0
    initial_interest_score: float = 0.0

@dataclass
class PrismSurvey:
    """Quantitative research data derived from PRISM responses."""
    id: Optional[int] = None
    session_id: int = 0
    creator_id: str = ""
    survey_type: str = ""
    scores_json: str = "{}" # Numerical answers 1-5
    final_parasocial_score: float = 0.0