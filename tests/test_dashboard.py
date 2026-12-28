import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import cv2
from dashboard_app import Dashboard
from src.settings.settings_manager import SettingsManager
from src.utils.eye_utils import LEFT_EYE, RIGHT_EYE, MOUTH


class DashboardSmokeTest(unittest.TestCase):
    def test_video_recovery_and_pages(self):
        with tempfile.TemporaryDirectory() as folder:
            video = str(Path(folder) / "sample.avi")
            image = cv2.imread("phone_test_frame.jpg")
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
            labels = []
            worker_ticks = []

            def observe():
                if app.pending is not None and not app.pending.done():
                    worker_ticks.append(True)
                if app.current_result is not None:
                    labels.append(app.dashboard_page.bottom.detection_card.ml_label.cget("text"))
                if app.source_active:
                    app.after(10, observe)

            app.open_source(video)
            app.after(10, observe)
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
            self.assertTrue(worker_ticks)
            self.assertTrue(any(sample.ml_state in text for text in labels))
            self.assertIn("UNKNOWN", label)
            self.assertIsNone(app.dashboard_page.content.right.gauges.attention_gauge.gauge.value)
            app.sidebar.change_page("Live Monitoring")
            before = len(app.session_history)
            with patch("tkinter.filedialog.askopenfilename", return_value="videos/demo.mp4"):
                app.select_recorded_video()
            self.assertTrue(app.source_active)
            run_until_eof()
            self.assertGreater(len(app.session_history), before)
            self.assertFalse(app.live_monitoring_page.camera.connected)
            self.assertIsNone(app.engine.camera.cap)
            self.assertGreater(app.processed_fps, 0)

            # A new request during a read must wait, then replace the source once.
            app.open_source(video)
            with patch.object(app.engine.head_pose, "estimate_pose", return_value=None):
                initial = len(app.session_history)
                requests = []

                def switch_during_processing():
                    if app.pending is not None:
                        app.open_source(video)
                        requests.append(app.next_source)
                    elif app.source_active:
                        app.after(5, switch_during_processing)

                app.after(5, switch_during_processing)
                run_until_eof()
                self.assertEqual(requests, [video])
                self.assertIsNone(app.next_source)
                self.assertEqual(len(app.session_history), initial)

            # Simulate a hidden eye on a real FaceMesh frame. Only the
            # overlay should survive, never a prediction or a stale mesh.
            app.engine.start(video)
            try:
                with patch("src.detection.face_detector.visible_features", return_value=None), \
                        patch.object(app.engine, "draw_landmarks", wraps=app.engine.draw_landmarks) as draw:
                    ok, partial = app.engine.process_frame()
                    self.assertTrue(ok)
                    self.assertEqual(partial.tracking, "Check visibility")
                    self.assertTrue(partial.mesh_visible)
                    self.assertFalse(partial.face_detected)
                    card = app.dashboard_page.bottom.detection_card
                    card.update_data(partial)
                    self.assertEqual(card.face_label.cget("text"), "\u2705 Face")
                    self.assertIn("UNKNOWN", card.ml_label.cget("text"))
                    self.assertEqual(partial.ml_state, "UNKNOWN")
                    draw.assert_called_once()
                    face = draw.call_args.args[1].multi_face_landmarks[0]
                    h, w = partial.frame.shape[:2]
                    for index in LEFT_EYE + RIGHT_EYE + MOUTH:
                        point = face.landmark[index]
                        pixel = partial.frame[int(point.y * h), int(point.x * w)]
                        self.assertEqual(tuple(pixel), (0, 255, 0), index)
                black = image * 0
                with patch.object(app.engine.camera, "read_frame", return_value=(True, black)):
                    _, missing = app.engine.process_frame()
                    self.assertEqual(missing.tracking, "No face")
                    self.assertFalse(missing.mesh_visible)
                    self.assertFalse(missing.frame.any())
            finally:
                app.engine.stop()

            for page in ("Analytics", "Alerts", "Reports",
                         "Settings", "Help", "Reports", "Dashboard"):
                app.sidebar.change_page(page)
                app.update_idletasks()
            app.reports_page.report_generator.reports_folder = folder
            with patch("tkinter.messagebox.showinfo"):
                app.sidebar.generate_report()
            self.assertTrue(next(Path(folder).glob("*.pdf")).read_bytes().startswith(b"%PDF"))
            self.assertFalse(errors, errors)
