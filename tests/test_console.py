import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import cv2


class ConsoleSmokeTest(unittest.TestCase):
    def test_recording_with_initial_missing_face(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "assets").mkdir()
            shutil.copy("assets/alarm.wav", root / "assets")
            demo = cv2.VideoCapture("videos/demo.mp4")
            try:
                ok, image = demo.read()
                self.assertTrue(ok, "Cannot read the first frame of videos/demo.mp4")
            finally:
                demo.release()
            writer = cv2.VideoWriter(str(root / "clip.avi"), cv2.VideoWriter_fourcc(*"MJPG"),
                                     10, image.shape[1::-1])
            self.assertTrue(writer.isOpened())
            writer.write(image * 0)
            writer.write(image)
            writer.write(image)
            writer.release()
            run = subprocess.run([sys.executable, str(Path("app.py").resolve())],
                                 input="2\nclip.avi\n", text=True, cwd=root,
                                 capture_output=True, timeout=60)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertIn("Video completed.", run.stdout)
            self.assertTrue(list(root.glob("logs/*.csv")))
            self.assertTrue(next(root.glob("reports/*.pdf")).read_bytes().startswith(b"%PDF"))
            recording = cv2.VideoCapture(str(next(root.glob("outputs/*.mp4"))))
            try:
                for _ in range(3):
                    self.assertTrue(recording.read()[0])
            finally:
                recording.release()
