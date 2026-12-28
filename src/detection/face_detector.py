import cv2
import mediapipe as mp

from src.utils.eye_utils import LEFT_EYE, RIGHT_EYE, MOUTH, draw_eye_points, landmarks_to_pixels
from src.detection.tracking import prepare_frame, valid_pose, visible_features


class FaceDetector:

    def __init__(
        self,
        static_image_mode=False,
        max_num_faces=1,
        refine_landmarks=True,
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5,
    ):

        self.mp_face_mesh = mp.solutions.face_mesh
        self.mp_drawing = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles

        self.face_mesh = self.mp_face_mesh.FaceMesh(
            static_image_mode=static_image_mode,
            max_num_faces=max_num_faces,
            refine_landmarks=refine_landmarks,
            min_detection_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence,
        )

        print("FaceDetector initialized.")

    def detect_faces(self, frame):

        self.analysis_frame, self.low_light = prepare_frame(frame)
        rgb_frame = cv2.cvtColor(self.analysis_frame, cv2.COLOR_BGR2RGB)

        rgb_frame.flags.writeable = False

        results = self.face_mesh.process(rgb_frame)

        rgb_frame.flags.writeable = True

        return results

    def measure(self, results, estimator):
        if not results.multi_face_landmarks:
            return None, "No face"
        face = results.multi_face_landmarks[0]
        features = visible_features(self.analysis_frame, face)
        if features is None:
            return None, "Check visibility"
        pose = estimator.estimate_pose(self.analysis_frame, face)
        if not valid_pose(pose):
            return None, "Pose unavailable"
        return (*features, pose), "Tracking"

    def draw_landmarks(self, frame, results):
        """
        Draw facial landmarks on the frame.
        """

        if not results.multi_face_landmarks:
            return frame

        height, width = frame.shape[:2]
        for face_landmarks in results.multi_face_landmarks:

            self.mp_drawing.draw_landmarks(
                image=frame,
                landmark_list=face_landmarks,
                connections=self.mp_face_mesh.FACEMESH_TESSELATION,
                landmark_drawing_spec=None,
                connection_drawing_spec=self.mp_drawing_styles.get_default_face_mesh_tesselation_style(),
            )

            # Draw over the mesh, even when the face is unsuitable for scoring.
            # Skip off-screen landmarks individually, never reuse a previous frame.
            for indices in (LEFT_EYE, RIGHT_EYE, MOUTH):
                points = [face_landmarks.landmark[i] for i in indices]
                visible = [p for p in points if 0 <= p.x < 1 and 0 <= p.y < 1]
                draw_eye_points(frame, landmarks_to_pixels(visible, width, height))

        return frame