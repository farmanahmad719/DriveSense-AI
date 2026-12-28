import unittest
from unittest.mock import Mock, patch

import numpy as np
import pandas as pd

from src.detection.phone_detector import PhoneDetector
from src.ml.driver_risk_model import DriverRiskModel


class InferenceTests(unittest.TestCase):
    @patch("src.detection.phone_detector.YOLO")
    def test_skip_bound_and_immediate_resumption(self, yolo):
        detector = PhoneDetector()
        detector.detect = Mock()
        image = np.zeros((48, 64, 3), dtype=np.uint8)
        with patch("src.detection.phone_detector.time.monotonic", return_value=1):
            detector.scheduled_detect(image)
            detector.inference_cost = 0.05
            self.assertIsNone(detector.scheduled_detect(image))
            self.assertIsNotNone(detector.scheduled_detect(image))
            detector.inference_cost = 0.05
            self.assertIsNotNone(detector.scheduled_detect(image + 40))
            detector.inference_cost = 0.05
            detector.detected_frames = 1
            self.assertIsNotNone(detector.scheduled_detect(image + 40))
        detector.reset()
        self.assertIsNone(detector.previous_view)
        self.assertEqual(detector.detected_frames, 0)

    def test_scores_match_saved_forest(self):
        risk = DriverRiskModel()
        rows = pd.read_csv("data/ml_features.csv").iloc[::500]
        features = rows[list(risk.model.feature_names_in_)]
        expected = risk.model.predict(features)
        probabilities = risk.model.predict_proba(features)
        for i, row in enumerate(features.itertuples(index=False)):
            label, scores = risk.predict_scores(row)
            self.assertEqual(label, expected[i])
            np.testing.assert_allclose(list(scores.values()), probabilities[i])
