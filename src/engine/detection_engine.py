import cv2
from collections import deque
from collections import Counter
from src.camera.camera import CameraManager
from src.detection.face_detector import FaceDetector
from src.engine.detection_result import DetectionResult
from src.blink.blink_detector import BlinkDetector
from src.drowsiness.drowsiness_detector import DrowsinessDetector
from src.yawn.yawn_detector import YawnDetector
from src.scoring.fatigue_score import FatigueScore
from src.head_pose.head_pose_estimator import HeadPoseEstimator
from src.distraction.distraction_detector import DistractionDetector
from src.utils.screenshot_manager import ScreenshotManager
from src.detection.phone_detector import PhoneDetector
from src.ml.feature_collector import FeatureCollector
from src.ml.driver_risk_model import DriverRiskModel
from src.alerts.alarm import AlarmManager
from src.utils.eye_utils import draw_eye_points
from src.detection.tracking import Calibration


class DetectionEngine:

    def __init__(
        self,
        settings_manager=None
    ):

        self.settings_manager = settings_manager
        self.camera = CameraManager()
        self.calibration = Calibration()
        self.face_detector = FaceDetector()
        self.blink_detector = BlinkDetector()
        self.drowsiness_detector = DrowsinessDetector()
        self.yawn_detector = YawnDetector()
        self.fatigue_score = FatigueScore()
        self.head_pose = HeadPoseEstimator()
        self.distraction_detector = DistractionDetector()
        self.phone_detector = PhoneDetector()
        self.alarm = AlarmManager(
        settings_manager=settings_manager
    )
        self.screenshot_manager = ScreenshotManager()
        self.feature_collector = FeatureCollector()
        self.driver_risk_model = DriverRiskModel()
        self.ml_prediction_history = deque(
        maxlen=10
    )

        self.previous_drowsy = False
        self.previous_distracted = False
    def start(self, source):

        self.camera.open_camera(source)
        self.alarm.stop_alarm()
        self.calibration = Calibration()
        self.reset_tracking()
        self.drowsiness_detector = DrowsinessDetector()
        self.face_detector.face_mesh.reset()
        self.phone_detector.reset()

    def reset_tracking(self):
        self.calibration.interrupted()
        self.ml_prediction_history.clear()
        self.distraction_detector.reset()
        self.blink_detector.frame_counter = 0
        self.drowsiness_detector.closed_eye_frames = 0
        self.drowsiness_detector.is_drowsy = False
        self.yawn_detector.open_mouth_frames = 0
        self.yawn_detector.is_yawning = False
        self.previous_drowsy = self.previous_distracted = False

    def stop(self):

        self.alarm.stop_alarm()
        self.camera.release_camera()

    def get_width(self):

        return self.camera.get_width()

    def get_height(self):

        return self.camera.get_height()

    def get_fps(self):

        return self.camera.get_fps()

    def process_frame(self):

        ret, frame = self.camera.read_frame()

        if not ret:
            return False, None

        result = DetectionResult(frame=frame)

        phone_result = self.phone_detector.scheduled_detect(frame)
        result.phone_checked = phone_result is not None
        if result.phone_checked:
            result.phone_detected = phone_result["detected"]
            result.phone_confidence = phone_result["confidence"]
            result.phone_bbox = phone_result["bbox"]

        results = self.face_detector.detect_faces(frame)
        result.mesh_visible = bool(results.multi_face_landmarks)
        features, result.tracking = self.face_detector.measure(results, self.head_pose)
        result.low_light = self.face_detector.low_light
        if result.phone_detected:

            x1, y1, x2, y2 = (
                result.phone_bbox
            )

            cv2.rectangle(
                frame,
                (x1, y1),
                (x2, y2),
                (0, 0, 255),
                3
            )

            cv2.putText(
                frame,
                f"PHONE {result.phone_confidence:.2f}",
                (x1, y1 - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 0, 255),
                2
            )

        if features is None:
            # A turn can hide an eye while the current face mesh is still valid.
            result.frame = self.draw_landmarks(frame, results)
            self.reset_tracking()
            result.yawn_count = self.yawn_detector.total_yawns
            result.blink_count = self.blink_detector.total_blinks
            if result.phone_detected:
                self.alarm.play_alarm()
            else:
                self.alarm.stop_alarm()
            return True, result

        result.face_detected = True
        points, ear, mar, pose = features
        left_eye_pixels, right_eye_pixels, mouth_pixels = points
        result.pitch, result.yaw, result.roll = pose
        pitch, yaw = self.calibration.update(pose, ear)
        result.direction = self.get_head_direction(pitch, yaw)
        result.calibrated = self.calibration.offset is not None
        if result.calibrated:
            result.tracking = "Calibrated"
            self.drowsiness_detector.ear_threshold = self.calibration.eye_threshold
        result.ear_threshold = self.drowsiness_detector.ear_threshold
        result.ear = ear
        result.mar = mar

        # Blink Detection
        self.blink_detector.update(ear)
        result.blink_count = self.blink_detector.total_blinks

        # Yawn Detection
        self.yawn_detector.update(mar)
        
        result.yawn_count = self.yawn_detector.total_yawns

        # Drowsiness
        result.is_drowsy = self.drowsiness_detector.update(
            ear
        )
        # Fatigue Score
        result.fatigue_score = self.fatigue_score.update(
            result.is_drowsy,
            result.yawn_count,
        )

        # Distraction
        result.is_distracted = self.distraction_detector.update(
            result.direction, self.camera.video_time()
        )
        # ================= SCREENSHOTS =================

        screenshots = self.settings_manager is None or self.settings_manager.get("screenshot_enabled")
        if screenshots and result.is_drowsy and not self.previous_drowsy:

            result.drowsiness_screenshot = self.screenshot_manager.save(
                frame,
                "drowsiness"
            )

        if screenshots and result.is_distracted and not self.previous_distracted:

            result.distraction_screenshot = self.screenshot_manager.save(
                frame,
                "distraction"
            )

        self.previous_drowsy = result.is_drowsy
        self.previous_distracted = result.is_distracted
        # Alarm

        if (
            result.is_drowsy
            or result.is_distracted
            or result.phone_detected
        ):

            self.alarm.play_alarm()

        else:

            self.alarm.stop_alarm()

        # Draw Eye Points
        frame = draw_eye_points(frame, left_eye_pixels)
        frame = draw_eye_points(frame, right_eye_pixels)
        frame = draw_eye_points(frame, mouth_pixels)

        # Draw Face Mesh
        frame = self.draw_landmarks(
            frame,
            results,
        )

        result.frame = frame
        ml_state, scores = (
            self.driver_risk_model.predict_scores(
                result
            )
        )

        self.ml_prediction_history.append(
            ml_state
        )

        state_counts = Counter(
            self.ml_prediction_history
        )

        stable_state = state_counts.most_common(
            1
        )[0][0]

        result.ml_state = stable_state

        result.ml_confidence = scores[stable_state]
        
        # self.feature_collector.collect(
        #     result
        # )

        return True, result

    def draw_landmarks(self, frame, results):

        return self.face_detector.draw_landmarks(frame, results)
    
    def get_head_direction(self, pitch, yaw):

        YAW_THRESHOLD = 25
        PITCH_THRESHOLD = 20

        if yaw <= -YAW_THRESHOLD:
            return "LEFT"

        elif yaw >= YAW_THRESHOLD:
            return "RIGHT"

        elif pitch <= -PITCH_THRESHOLD:
            return "UP"

        elif pitch >= PITCH_THRESHOLD:
            return "DOWN"

        return "FORWARD"
