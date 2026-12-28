import customtkinter as ctk

from theme import *


class DriverCard(ctk.CTkFrame):

    def __init__(self, parent):

        super().__init__(
            parent,
            fg_color=CARD,
            corner_radius=18,
            height=180
        )

        self.pack_propagate(False)

        # ---------------- Title ----------------

        ctk.CTkLabel(
            self,
            text="👤 Driver",
            font=("Segoe UI", 14, "bold")
        ).pack(
            pady=(15, 30)
        )

        # ---------------- Status ----------------

        self.status_label = ctk.CTkLabel(
            self,
            text="UNKNOWN",
            text_color=TEXT_SECONDARY,
            font=("Segoe UI", 28, "bold")
        )

        self.status_label.pack()

        self.current_status = "UNKNOWN"
        self.blink_on = True
        self.blink_job = None

    # =======================================

    def set_status(self, status):

        if self.current_status == status.upper():
            return
        if self.blink_job is not None:
            self.after_cancel(self.blink_job)
            self.blink_job = None
            self.blink_on = True
        self.current_status = status.upper()
        if self.current_status == "UNKNOWN":
            self.status_label.configure(text="UNKNOWN", text_color=TEXT_SECONDARY)
            return

        if self.current_status == "AWAKE":

            self.status_label.configure(
                text="AWAKE",
                text_color=ACCENT
            )

        elif self.current_status == "DROWSY":

            self.status_label.configure(
                text="DROWSY",
                text_color=RED
            )

            self.blink_status()

        elif self.current_status == "DISTRACTED":

            self.status_label.configure(
                text="DISTRACTED",
                text_color=RED
            )

            self.blink_status()

    # =======================================

    def update_data(self, result):

        if not result.face_detected:
            self.set_status("UNKNOWN")
        elif result.is_drowsy:

            self.set_status(
                "DROWSY"
            )

        elif result.is_distracted:

            self.set_status(
                "DISTRACTED"
            )

        else:

            self.set_status(
                "AWAKE"
            )

    # =======================================

    def blink_status(self):

        if self.current_status in ("AWAKE", "UNKNOWN"):
            return

        if self.blink_on:

            self.status_label.configure(
                text_color=RED
            )

        else:

            self.status_label.configure(
                text_color=CARD
            )

        self.blink_on = not self.blink_on

        self.blink_job = self.after(
            500,
            self.blink_status
        )