import customtkinter as ctk
from theme import *
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from src.engine.detection_result import DetectionResult
from tkinter import filedialog, messagebox
from src.components.sidebar import Sidebar
from src.components.navbar import Navbar
from src.engine.detection_engine import DetectionEngine
from src.alerts.alert_system import AlertSystem
from src.settings.settings_manager import SettingsManager
from src.pages.dashboard_page import DashboardPage
from src.pages.monitor_display import MonitorDisplay
from src.pages.live_monitoring import LiveMonitoringPage
from src.pages.analytics import AnalyticsPage
from src.pages.alerts import AlertsPage
from src.pages.reports import ReportsPage
from src.pages.settings import SettingsPage
from src.pages.help import HelpPage

class Dashboard(ctk.CTk):

    def __init__(self):

        super().__init__()

        self.title("DriveSense AI")

        self.geometry("1600x900")

        self.minsize(1400, 800)

        self.configure(fg_color=BACKGROUND)
        # ================= BACKEND =================

        self.settings_manager = SettingsManager()

        self.engine = DetectionEngine(
            settings_manager=self.settings_manager
        )

        self.protocol("WM_DELETE_WINDOW", self.destroy)
        # ================= ALERT SYSTEM =================

        self.alert_system = AlertSystem()

        self.current_result = None
        self.session_history = []
        self.last_history_time = 0

        # ================= GRID =================

        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)

        self.grid_rowconfigure(0, weight=1)

        # ================= SIDEBAR =================

        self.sidebar = Sidebar(
            self,
            self.show_page
        )

        self.sidebar.grid(
            row=0,
            column=0,
            sticky="ns"
        )

        # ================= MAIN AREA =================

        self.main = ctk.CTkFrame(
            self,
            fg_color=BACKGROUND,
            corner_radius=0
        )

        self.main.grid(
            row=0,
            column=1,
            sticky="nsew"
        )

        self.main.grid_rowconfigure(0, weight=0)
        self.main.grid_rowconfigure(1, weight=1)

        self.main.grid_columnconfigure(0, weight=1)

        # ================= NAVBAR =================

        self.navbar = Navbar(self.main)

        self.navbar.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=20,
            pady=20
        )

        # ================= PAGE CONTAINER =================

        self.page_container = ctk.CTkFrame(
            self.main,
            fg_color="transparent"
        )

        self.page_container.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=20,
            pady=(0,20)
        )

        self.page_container.grid_rowconfigure(0, weight=1)
        self.page_container.grid_columnconfigure(0, weight=1)

        # ================= LOAD DASHBOARD PAGE =================
        self.worker = ThreadPoolExecutor(max_workers=1)
        self.pending = None
        self.next_source = None
        self.source_active = False
        self.processed_fps = 0
        self.current_page = None
        self.show_page("Dashboard")
        self.show_disconnected()
        self.start_live_camera()

    def show_page(self, page):

    # Hide current page
        if self.current_page is not None:

            self.current_page.grid_forget()

        # ================= DASHBOARD =================

        if page == "Dashboard":

            if not hasattr(self, "dashboard_page"):

                self.dashboard_page = DashboardPage(
                self.page_container,
                self,
                self.alert_system
            )
            self.current_page = self.dashboard_page

        # ================= LIVE MONITORING =================

        elif page == "Live Monitoring":

            if not hasattr(self, "live_monitoring_page"):

                self.live_monitoring_page = LiveMonitoringPage(
                    self.page_container,
                    self
                )

            self.current_page = self.live_monitoring_page

        # ================= ANALYTICS =================

        elif page == "Analytics":

            if not hasattr(self, "analytics_page"):
                self.analytics_page = AnalyticsPage(self.page_container, self)
            self.current_page = self.analytics_page

        # ================= ALERTS =================

        elif page == "Alerts":

            if not hasattr(self, "alerts_page"):

                self.alerts_page = AlertsPage(
                self.page_container,
                self.alert_system
            )
            self.current_page = self.alerts_page

        # ================= REPORTS =================

        elif page == "Reports":

            if not hasattr(self, "reports_page"):
                self.reports_page = ReportsPage(self.page_container, self)
            self.current_page = self.reports_page

        # ================= SETTINGS =================

        # ================= HELP =================

        elif page == "Help":

            if not hasattr(self, "help_page"):

                self.help_page = HelpPage(
                    self.page_container
                )

            self.current_page = self.help_page

        # ================= HELP =================

        elif page == "Settings":

            if not hasattr(self, "settings_page"):

                self.settings_page = SettingsPage(
                    self.page_container,
                    self.settings_manager
                )

            self.current_page = self.settings_page

        if page == "Analytics":
            self.current_page.update_data(self.session_history)

        # ================= SHOW PAGE =================

        self.current_page.grid(
            row=0,
            column=0,
            sticky="nsew"
        )
    def update_detection(self):

        if not self.source_active:
            return
        if self.pending is None:
            self.pending = self.worker.submit(self.engine.process_frame)
        if not self.pending.done():
            self.after(8, self.update_detection)
            return

        pending, self.pending = self.pending, None
        try:
            ret, result = pending.result()
        except Exception as error:
            self.engine.stop()
            self.source_active = False
            self.current_result = None
            self.next_source = None
            self.show_disconnected()
            messagebox.showerror("Monitoring stopped", str(error), parent=self)
            return

        if self.next_source is not None:
            source, self.next_source = self.next_source, None
            self.open_source(source)
            self.after(1, self.update_detection)
            return
        if not ret:
            self.engine.stop()
            self.source_active = False
            self.current_result = None
            self.show_disconnected()
            return

        if ret and result is not None:

            self.frame_count += 1
            current_time = time.monotonic()
            elapsed = current_time - self.fps_start
            if elapsed >= 1:
                self.processed_fps = self.frame_count / elapsed
                self.frame_count = 0
                self.fps_start = current_time
            self.current_result = result
            display = self.monitor_display.update(result)
            if self.current_page is not self.dashboard_page:
                self.dashboard_page.bottom.alert_card.update_data(result)

            # ---------------- LIVE UI ----------------

            if hasattr(
                self.current_page,
                "update_detection_result"
            ):

                self.current_page.update_detection_result(display)

            # ---------------- SESSION HISTORY ----------------

            if result.face_detected and current_time - self.last_history_time >= 1:

                self.session_history.append(replace(result, frame=None))

                self.last_history_time = current_time

                if hasattr(self.current_page, "update_data"):
                    self.current_page.update_data(self.session_history)

        self.after(1, self.update_detection)

    def select_recorded_video(self):

        video_path = filedialog.askopenfilename(
            title="Select Recorded Video",
            filetypes=[
                (
                    "Video Files",
                    "*.mp4 *.avi *.mov *.mkv"
                ),
                (
                    "All Files",
                    "*.*"
                )
            ]
        )

        if not video_path:

            return

        self.open_source(video_path)

    def start_live_camera(self):

        camera_id = self.settings_manager.get(
            "camera_id"
        )

        self.open_source(camera_id)

    def open_source(self, source):
        # Only replace the capture between frames, never during a worker read.
        if self.pending is not None:
            self.next_source = source
            return
        was_active = self.source_active
        try:
            self.engine.start(source)
        except RuntimeError as error:
            if not was_active:
                self.show_disconnected()
            messagebox.showwarning("DriveSense AI", f"{error}\nUse Live Monitoring to retry or select a video.", parent=self)
            return
        self.current_result = None
        self.show_disconnected()
        self.monitor_display = MonitorDisplay()
        self.fps_start = time.monotonic()
        self.frame_count = 0
        self.processed_fps = 0
        self.source_active = True
        self.last_history_time = 0
        if not was_active:
            self.after(30, self.update_detection)

    def show_disconnected(self):
        self.dashboard_page.content.camera.camera.set_connection(False)
        offline = DetectionResult(frame=None, tracking="Offline", phone_checked=False)
        self.dashboard_page.content.right.update_data(offline, "-")
        self.dashboard_page.bottom.driver_card.set_status("UNKNOWN")
        self.dashboard_page.bottom.trip_card.update_data(offline)
        self.dashboard_page.bottom.detection_card.update_data(offline)
        if hasattr(self, "live_monitoring_page"):
            self.live_monitoring_page.camera.set_connection(False)
            self.live_monitoring_page.driver.update_data(offline)

    def destroy(self):
        self.source_active = False
        self.worker.shutdown(wait=True, cancel_futures=True)
        self.engine.stop()
        self.engine.face_detector.face_mesh.close()
        super().destroy()
