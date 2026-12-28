"""Manual benchmark. Run from the repository root using python -m tests.benchmark_monitoring."""
import argparse
import os
import time

import cv2
import psutil

from src.detection.face_detector import FaceDetector
from src.engine.detection_engine import DetectionEngine
from src.settings.settings_manager import SettingsManager


def main(cycles):
    os.environ["SDL_AUDIODRIVER"] = "dummy"
    settings = SettingsManager()
    settings.settings.update(screenshot_enabled=False, alarm_enabled=False)
    engine = DetectionEngine(settings)
    frame = cv2.imread("phone_test_frame.jpg")
    detector = FaceDetector(static_image_mode=True)
    try:
        for scale in (1, .5, .25, .15, .10, .08, .05, .03, .02, .01, 0):
            dim = cv2.convertScaleAbs(frame, alpha=scale)
            result = detector.detect_faces(dim)
            print(f"scale={scale:.2f} mesh={bool(result.multi_face_landmarks)}")
    finally:
        detector.face_mesh.close()

    process = psutil.Process()
    try:
        for cycle in range(cycles):
            engine.start("videos/demo.mp4")
            for _ in range(10):
                if not engine.process_frame()[0]:
                    raise RuntimeError("Demo ended during warm-up")
            faces = 0
            calls = 0
            start = time.perf_counter()
            cpu = time.process_time()
            for _ in range(110):
                ok, result = engine.process_frame()
                if not ok:
                    raise RuntimeError("Incomplete playback")
                faces += int(result.face_detected)
                calls += int(getattr(result, "phone_checked", True))
            elapsed = time.perf_counter() - start
            cpu_ms = (time.process_time() - cpu) * 1000 / 110
            print(f"cycle={cycle+1} fps={110/elapsed:.2f} cpu_ms={cpu_ms:.1f} "
                  f"faces={faces} yolo={calls} "
                  f"rss_mib={process.memory_info().rss/2**20:.1f}")
            engine.stop()
    finally:
        engine.stop()
        engine.face_detector.face_mesh.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--cycles", type=int, default=1)
    main(parser.parse_args().cycles)
