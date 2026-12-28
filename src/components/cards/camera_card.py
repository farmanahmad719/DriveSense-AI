import customtkinter as ctk
import cv2

from PIL import Image

from theme import *

class CameraCard(ctk.CTkFrame):

    def __init__(self, parent, large=False):

        super().__init__(
            parent,
            fg_color=CARD,
            corner_radius=20,
            width=400,
            height=350
        )

        #self.grid_propagate(False)
        self.pack_propagate(False)

        # =========================
        # Header
        # =========================

        header = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        header.pack(
            fill="x",
            padx=20,
            pady=(15,10)
        )

        title = ctk.CTkLabel(
            header,
            text="🎥 Live Camera Feed",
            font=("Segoe UI",18,"bold")
        )

        title.pack(side="left")

        live_frame = ctk.CTkFrame(
            header,
            fg_color="transparent"
        )

        live_frame.pack(side="right")

        self.live_dot = ctk.CTkLabel(
            live_frame,
            text="●",
            text_color=ACCENT,
            font=("Segoe UI", 14, "bold")
        )

        self.live_dot.pack(side="left", padx=(0, 4))

        self.live_label = ctk.CTkLabel(
            live_frame,
            text="LIVE",
            font=("Segoe UI", 13, "bold")
        )
        self.live_label.pack(side="left")

        self.connected = False
        self.live_visible = True
        self.blink_live()

        # =========================
        # Camera Area
        # =========================

        if large:
            camera_height = 470
            camera_width = 650
        else:
            camera_height = 280
            camera_width = 370

        self.camera_frame = ctk.CTkFrame(
            self,
            fg_color="#202938",
            corner_radius=15,
            width=camera_width,
            height=camera_height
        )

        self.camera_frame.pack(
            padx=15,
            pady=(0,15)
        )

        self.camera_frame.pack_propagate(False)

        self.camera_label = ctk.CTkLabel(
            self.camera_frame,
            text="Camera Preview\n(Waiting for Backend)",
            font=("Segoe UI",18)
        )

        self.camera_label.place(
            relx=0.5,
            rely=0.5,
            anchor="center"
        )

        # =========================
        # Status Section
        # =========================

        status = ctk.CTkFrame(
            self,
            fg_color="#202938",
            corner_radius=15
        )

        status.pack(
            fill="x",
            padx=15,
            pady=(0,15)
        )

        info = [
            ("🟢 Status", "Connected"),
            ("⚡ FPS", "30"),
            ("📐 Resolution", "640 × 480")
        ]

        for title, value in info:

            row = ctk.CTkFrame(
                status,
                fg_color="transparent"
            )

            row.pack(
                fill="x",
                padx=15,
                pady=8
            )

            ctk.CTkLabel(
                row,
                text=title,
                font=("Segoe UI",13)
            ).pack(side="left")

            value_label = ctk.CTkLabel(
                row,
                text=value,
                font=("Segoe UI",13,"bold")
            )

            value_label.pack(side="right")

            if title == "🟢 Status":
                self.status_label = value_label

            elif "FPS" in title:
                self.fps_label = value_label
            else:
                self.resolution_label = value_label

        self.set_connection(False)

    def blink_live(self):

        if self.connected and self.live_visible:
            self.live_dot.configure(text_color=ACCENT)
        else:
            self.live_dot.configure(text_color=CARD)

        self.live_visible = not self.live_visible

        self.after(500, self.blink_live)

    def set_connection(self, connected):

        self.connected = connected
        self.live_label.configure(text="LIVE" if connected else "OFFLINE")
        if connected:

            self.status_label.configure(
                text="Connected",
                text_color=ACCENT
            )

        else:

            self.camera_label.configure(image=None, text="No input")
            self.camera_label._label.configure(image="")
            self.camera_label.image = None
            self.fps_label.configure(text="-")
            self.resolution_label.configure(text="-")
            self.status_label.configure(
                text="Disconnected",
                text_color=RED
            )
            
    def update_tracking(self, result):
        status = result.tracking
        if result.low_light:
            status += " | Low light"
        if self.status_label.cget("text") != status:
            self.status_label.configure(text=status, text_color=(
                ACCENT if result.face_detected and not result.low_light else ORANGE
            ))

    def update_frame(self, frame, fps):
        if not self.connected:
            self.set_connection(True)
        height, width = frame.shape[:2]
        self.resolution_label.configure(text=f"{width} x {height}")
        self.fps_label.configure(text=f"{fps:.1f}" if fps else "-")

        frame = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        image = Image.fromarray(frame)

        image = image.resize(
            (
                self.camera_frame.winfo_width(),
                self.camera_frame.winfo_height()
            )
        )

        photo = ctk.CTkImage(light_image=image, size=image.size)

        self.camera_label.configure(
            image=photo,
            text=""
        )

        self.camera_label.image = photo
