import unittest

import cv2
import numpy as np

from src.detection.face_detector import FaceDetector
from src.detection.tracking import Calibration, prepare_frame, valid_pose, visible_features
from src.distraction.distraction_detector import DistractionDetector
from src.head_pose.head_pose_estimator import HeadPoseEstimator
from src.utils.eye_utils import LEFT_EYE, RIGHT_EYE, MOUTH


class TrackingTests(unittest.TestCase):
    def test_stable_calibration_and_bounds(self):
        c = Calibration()
        for _ in range(30):
            c.update((0, 40, 0), 0.32)
            c.update((0, 0, 0), 0.1)
        self.assertIsNone(c.offset)
        for _ in range(24):
            pose = c.update((12, -12, 0), 0.28)
        self.assertEqual(pose, (6, -4))
        self.assertAlmostEqual(c.eye_threshold, 0.21)
        self.assertEqual(c.update((0, 45, 0), 0.24), pose)
        c.interrupted()
        self.assertEqual(c.update((0, 45, 0), 0.24), (-6, 53))

    def test_camera_offset_with_jitter(self):
        c = Calibration()
        for _ in range(24):
            c.update((3, 26, 0), 0.32)
        self.assertIsNone(c.offset)
        for i in range(24):
            c.update((3, 10 if i in (2, 15) else 20, 0), 0.32)
        self.assertEqual(c.offset, (3, 8))
        for _ in range(3):
            _, corrected = c.update((3, 40, 0), 0.32)
        self.assertGreater(corrected, 25)

    def test_distraction_requires_continuous_observations(self):
        detector = DistractionDetector()
        self.assertFalse(detector.update("LEFT", 0))
        self.assertFalse(detector.update("DOWN", 2))
        self.assertTrue(detector.update("DOWN", 3.5))
        self.assertFalse(detector.update("UNKNOWN", 4))
        self.assertFalse(detector.update("DOWN", 10))
        self.assertFalse(detector.update("FORWARD", 12))

    def test_unusable_pose(self):
        for pose in (None, (float("nan"), 0, 0), (0, 90, 0)):
            self.assertFalse(valid_pose(pose))

    def test_overlay_follows_current_landmarks_and_skips_cropped_points(self):
        image = cv2.imread("phone_test_frame.jpg")
        detector = FaceDetector(static_image_mode=True)
        self.addCleanup(detector.face_mesh.close)
        results = detector.detect_faces(image)
        face = results.multi_face_landmarks[0]
        h, w = image.shape[:2]
        green = (0, 255, 0)
        before = detector.draw_landmarks(np.zeros_like(image), results)
        for index in LEFT_EYE + RIGHT_EYE + MOUTH:
            point = face.landmark[index]
            self.assertEqual(tuple(before[int(point.y*h), int(point.x*w)]), green)

        # Move the entire mesh, then crop a single eye corner.
        for point in face.landmark:
            point.x += 0.05
        face.landmark[LEFT_EYE[0]].x = -0.01
        after = detector.draw_landmarks(np.zeros_like(image), results)
        for index in LEFT_EYE[1:] + RIGHT_EYE + MOUTH:
            point = face.landmark[index]
            self.assertEqual(tuple(after[int(point.y*h), int(point.x*w)]), green)
        self.assertFalse(np.any(np.all(after[:, :4] == green, axis=2)))

    def test_visibility_and_exposure(self):
        image = cv2.imread("phone_test_frame.jpg")
        detector = FaceDetector(static_image_mode=True)
        self.addCleanup(detector.face_mesh.close)
        self.assertIs(prepare_frame(image)[0], image)
        black = np.zeros_like(image)
        self.assertFalse(detector.detect_faces(black).multi_face_landmarks)
        dim = cv2.convertScaleAbs(image, alpha=0.05)
        result = detector.detect_faces(dim)
        self.assertTrue(detector.low_light)
        self.assertGreater(detector.analysis_frame.mean(), dim.mean())
        features, _ = detector.measure(result, HeadPoseEstimator())
        self.assertIsNotNone(features)
        face = result.multi_face_landmarks[0]
        self.assertIsNone(visible_features(black, face))
        self.assertIsNone(visible_features(np.full_like(image, 255), face))
        face.landmark[33].x = -0.1
        self.assertIsNone(visible_features(image, face))
