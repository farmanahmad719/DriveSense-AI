from dataclasses import dataclass


@dataclass
class DetectionResult:

    frame: any

    face_detected: bool = False
    mesh_visible: bool = False

    ear: float = 0.0

    mar: float = 0.0

    pitch: float = 0.0

    yaw: float = 0.0

    roll: float = 0.0

    direction: str = "UNKNOWN"
    tracking: str = "No face"
    low_light: bool = False
    calibrated: bool = False
    ear_threshold: float = 0.25

    blink_count: int = 0

    yawn_count: int = 0

    fatigue_score: int = 0

    is_drowsy: bool = False

    is_distracted: bool = False
    
    phone_checked: bool = True
    phone_detected: bool = False

    phone_confidence: float = 0.0

    phone_bbox: tuple = None
    
    distraction_screenshot: str | None = None
    drowsiness_screenshot: str | None = None

    ml_state: str = "UNKNOWN"

    ml_confidence: float = 0.0