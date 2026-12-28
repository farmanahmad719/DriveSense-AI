import unittest
from dataclasses import replace

from src.engine.detection_result import DetectionResult
from src.pages.monitor_display import MonitorDisplay


class MonitorDisplayTests(unittest.TestCase):
    def setUp(self):
        self.display = MonitorDisplay()
        self.good = DetectionResult(frame=None, face_detected=True, ear=0.3,
                                    tracking="Calibrated", ml_state="SAFE")
        self.lost = DetectionResult(frame=None)

    def test_loss_is_immediate_but_recovery_requires_three_valid_frames(self):
        update = self.display.update
        self.assertTrue(update(self.good).face_detected)
        for _ in range(5):
            self.assertFalse(update(self.lost).face_detected)
            self.assertFalse(update(self.good).face_detected)
            self.assertEqual(update(self.good).ml_state, "UNKNOWN")
        self.assertEqual(update(self.good).tracking, "Calibrated")
        self.assertEqual(self.good.ml_state, "SAFE")

    def test_reason_noise_and_alerts(self):
        update = self.display.update
        update(self.lost)
        other = replace(self.lost, tracking="Check visibility")
        self.assertEqual(update(other).tracking, "No face")
        self.assertEqual(update(other).tracking, "No face")
        self.assertEqual(update(other).tracking, "Check visibility")
        self.assertTrue(update(replace(self.good, phone_detected=True)).phone_detected)
        self.assertTrue(update(replace(self.good, is_drowsy=True)).face_detected)

    def test_confidence_does_not_mix_classes_or_bridge_gaps(self):
        update = self.display.update
        update(replace(self.good, ml_confidence=0.6))
        self.assertAlmostEqual(update(replace(self.good, ml_confidence=1)).ml_confidence, 0.8)
        risk = replace(self.good, ml_state="DROWSY", ml_confidence=0.4)
        self.assertAlmostEqual(update(risk).ml_confidence, 0.4)
        update(self.lost)
        self.assertAlmostEqual(update(replace(risk, is_drowsy=True, ml_confidence=0.9)).ml_confidence, 0.9)

    def test_eye_spike_is_filtered_without_changing_measurement(self):
        for _ in range(4):
            self.display.update(self.good)
        spike = replace(self.good, ear=0.12)
        self.assertEqual(self.display.update(spike).ear, 0.3)
        self.assertEqual(spike.ear, 0.12)
        self.display.update(spike)
        self.assertEqual(self.display.update(spike).ear, 0.12)
