import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import cv2
from dashboard_app import Dashboard
from src.settings.settings_manager import SettingsManager


class DashboardSmokeTest(unittest.TestCase):
    def test_video_recovery_and_pages(self):
        with tempfile.TemporaryDirectory() as folder:
            video = str(Path(folder) / "sample.avi")
            demo = cv2.VideoCapture("videos/demo.mp4")
            try:
                ok, image = demo.read()
                self.assertTrue(ok, "Cannot read the first frame of videos/demo.mp4")
            finally:
                demo.release()
            writer = cv2.VideoWriter(video, cv2.VideoWriter_fourcc(*"MJPG"),
                                     10, image.shape[1::-1])
            self.assertTrue(writer.isOpened())
            for _ in range(3):
                writer.write(image)
            writer.release()

            with patch.object(SettingsManager, "load", lambda obj: obj.settings.update(camera_id=video + ".missing")), \
                    patch("tkinter.messagebox.showwarning") as warning:
                app = Dashboard()
                warning.assert_called_once()
            self.addCleanup(app.destroy)
            errors = []
            app.report_callback_exception = lambda *args: errors.append(args)
            app.settings_manager.settings.update(alarm_enabled=False, screenshot_enabled=False)
            app.update_idletasks()
            self.assertFalse(app.source_active)
            app.open_source(video)
            with patch("tkinter.messagebox.showwarning") as warning:
                app.open_source(video + ".missing")
                warning.assert_called_once()
            def wait_for_eof():
                if app.source_active and not errors:
                    app.after(50, wait_for_eof)
                else:
                    app.quit()

            def run_until_eof():
                app.after(50, wait_for_eof)
                timeout = app.after(60000, app.quit)
                app.mainloop()
                app.after_cancel(timeout)
                self.assertFalse(errors, errors)
                self.assertFalse(app.source_active)

            run_until_eof()
            sample = app.session_history[0]
            self.assertIsNone(sample.frame)
            model = app.engine.driver_risk_model
            self.assertEqual(list(model.model.feature_names_in_),
                             "ear mar pitch yaw roll blink_count yawn_count".split())
            self.assertEqual(model.predict(sample), (sample.ml_state, sample.ml_confidence))
            label = app.dashboard_page.bottom.detection_card.ml_label.cget("text")
            self.assertIn(sample.ml_state, label)
            app.sidebar.change_page("Live Monitoring")
            before = len(app.session_history)
            with patch("tkinter.filedialog.askopenfilename", return_value="videos/demo.mp4"):
                app.select_recorded_video()
            self.assertTrue(app.source_active)
            run_until_eof()
            self.assertGreater(len(app.session_history), before)
            self.assertFalse(app.live_monitoring_page.camera.connected)
            self.assertIsNone(app.engine.camera.cap)

            for page in ("Analytics", "Alerts", "Reports",
                         "Settings", "Help", "Reports", "Dashboard"):
                app.sidebar.change_page(page)
                app.update_idletasks()
            app.reports_page.report_generator.reports_folder = folder
            with patch("tkinter.messagebox.showinfo"):
                app.sidebar.generate_report()
            self.assertTrue(next(Path(folder).glob("*.pdf")).read_bytes().startswith(b"%PDF"))
            self.assertFalse(errors, errors)
