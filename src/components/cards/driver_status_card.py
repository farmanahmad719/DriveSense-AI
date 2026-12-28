import customtkinter as ctk
from theme import *
import time

class DriverStatusCard(ctk.CTkFrame):

    def __init__(self, parent):

        super().__init__(
            parent,
            fg_color=CARD,
            corner_radius=18,
            height=420
        )

        self.pack_propagate(False)

        # ---------------- Title ----------------

        ctk.CTkLabel(
            self,
            text="👤 Driver Status",
            font=("Segoe UI", 16, "bold")
        ).pack(pady=(15, 5))

        # ---------------- Main Status ----------------

        self.status_label = ctk.CTkLabel(
            self,
            text="UNKNOWN",
            text_color="#00E676",
            font=("Segoe UI", 34, "bold")
        )

        self.status_label.pack(pady=(15, 15))

        self.started = time.monotonic()
        self.blink = True
        self.animate_status()

        # ---------------- Divider ----------------

        ctk.CTkFrame(
            self,
            fg_color="#2A3445",
            height=2
        ).pack(fill="x", padx=20, pady=(0, 15))
        self.metric_labels = {}
        # ---------------- Live Metrics ----------------

        for name in ("Attention", "Fatigue", "Eyes", "Head", "Blinks", "Yawns", "Phone"):
            self.add_row(name, "-")
        # ---------------- Divider ----------------

        ctk.CTkFrame(
            self,
            fg_color="#2A3445",
            height=2
        ).pack(fill="x", padx=20, pady=15)

        # ---------------- Session ----------------

        bottom = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        bottom.pack(fill="x", padx=20)

        ctk.CTkLabel(
            bottom,
            text="Session",
            font=("Segoe UI", 13)
        ).pack(side="left")

        self.session_label = ctk.CTkLabel(
            bottom,
            text="00:00:00",
            font=("Segoe UI", 13, "bold")
        )

        self.session_label.pack(side="right")

    # =======================================

    def add_row(self, title, value):

        row = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        row.pack(
            fill="x",
            padx=20,
            pady=6
        )

        ctk.CTkLabel(
            row,
            text=title,
            font=("Segoe UI", 13)
        ).pack(side="left")

        value_label = ctk.CTkLabel(
            row,
            text=value,
            font=("Segoe UI", 13, "bold")
        )

        value_label.pack(side="right")
        self.metric_labels[title] = value_label
        

    # =======================================

    def animate_status(self):

        status = self.status_label.cget("text")

        if status in ["DROWSY", "DISTRACTED"]:

 
            if self.blink:

                self.status_label.configure(
                    text_color="#00E676"
                )

            else:

                self.status_label.configure(
                    text_color=CARD
                )

            self.blink = not self.blink

        else:

            self.status_label.configure(
                text_color=ACCENT if status == "AWAKE" else TEXT_SECONDARY
            )

            self.blink = True

            
        self.after(
            500,
            self.animate_status
        )

    # =======================================

    def set_status(self, status):

        status = status.upper()

        self.status_label.configure(text=status)

        if status == "AWAKE":

            self.status_label.configure(
                text_color="#00E676"
            )

        elif status in ["DROWSY", "DISTRACTED"]:

            self.status_label.configure(
                text_color="#FF3B30"
            )

        else:

            self.status_label.configure(
                text_color="white"
            )
    def update_data(self, result):

    # ---------------- Status ----------------

        elapsed = int(time.monotonic() - self.started)
        self.session_label.configure(text=f"{elapsed//3600:02}:{elapsed//60%60:02}:{elapsed%60:02}")
        phone = "DETECTED" if result.phone_detected else "NOT DETECTED"
        if not result.phone_checked:
            phone = "-" if result.tracking == "Offline" else self.metric_labels["Phone"].cget("text")
        if not result.face_detected:
            self.set_status("UNKNOWN")
            for label in self.metric_labels.values():
                label.configure(text="-")
            self.metric_labels["Phone"].configure(text=phone)
            return

        if result.is_drowsy:

            self.set_status("DROWSY")

        elif result.is_distracted:

            self.set_status("DISTRACTED")

        else:

            self.set_status("AWAKE")

        # ---------------- Attention ----------------

        attention = max(
            0,
            min(
                100,
                100 - result.fatigue_score
            )
        )

        self.metric_labels["Attention"].configure(
            text=f"{attention}%"
        )

        # ---------------- Fatigue ----------------

        self.metric_labels["Fatigue"].configure(
            text=f"{result.fatigue_score}%"
        )

        # ---------------- Eyes ----------------

        eyes = "CLOSED" if result.ear < result.ear_threshold else "OPEN"

        self.metric_labels["Eyes"].configure(
            text=eyes
        )

        # ---------------- Head ----------------

        self.metric_labels["Head"].configure(
            text=result.direction
        )

        # ---------------- Blinks ----------------

        self.metric_labels["Blinks"].configure(
            text=str(result.blink_count)
        )

        # ---------------- Yawns ----------------

        self.metric_labels["Yawns"].configure(
            text=str(result.yawn_count)
        )
        # ---------------- Phone ----------------

        self.metric_labels["Phone"].configure(
            text=phone
        )
