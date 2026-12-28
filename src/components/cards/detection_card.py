import customtkinter as ctk

from theme import *

class DetectionCard(ctk.CTkFrame):

    def __init__(self, parent):

        super().__init__(
            parent,
            fg_color=CARD,
            corner_radius=18,
            height=230
        )

        self.pack_propagate(False)

        # ---------------- Title ----------------

        ctk.CTkLabel(
            self,
            text="🤖 AI Detection",
            font=("Segoe UI", 14, "bold")
        ).pack(
            pady=7
        )

        # ---------------- Detection Labels ----------------

        self.face_label = self.create_detection_label(
            "Face"
        )

        self.eyes_label = self.create_detection_label(
            "Eyes"
        )

        self.phone_label = self.create_detection_label(
            "Phone"
        )

        self.head_label = self.create_detection_label(
            "Head"
        )
        self.ml_label = self.create_detection_label(
            "ML: UNKNOWN"
        )
    # =======================================

    def create_detection_label(self, name):

        label = ctk.CTkLabel(
            self,
            text=f"❌ {name}",
            anchor="w"
        )

        label.pack(
            anchor="w",
            padx=18,
            pady=3
        )

        return label

    # =======================================

    def update_data(self, result):

        # ---------------- Face ----------------

        if result.face_detected:

            self.face_label.configure(
                text="✅ Face"
            )

        else:

            self.face_label.configure(
                text="❌ Face"
            )

        # ---------------- Eyes ----------------

        if result.is_drowsy:

            self.eyes_label.configure(
                text="❌ Eyes"
            )

        else:

            self.eyes_label.configure(
                text="✅ Eyes"
            )

        # ---------------- Phone ----------------

        # ---------------- Phone ----------------

        if not result.phone_checked:
            if result.tracking == "Offline":
                self.phone_label.configure(text="Phone -")
        elif result.phone_detected:

            self.phone_label.configure(
                text="✅ Phone"
            )

        else:

            self.phone_label.configure(
                text="❌ Phone"
            )
        # ---------------- Head ----------------

        if result.direction == "FORWARD":

            self.head_label.configure(
                text="✅ Head"
            )

        else:

            self.head_label.configure(
                text="⚠️ Head"
            )       
        if not result.face_detected:
            self.head_label.configure(text="Head -")
            self.eyes_label.configure(text="Eyes -")
            self.ml_label.configure(text="ML: UNKNOWN")
            return
        ml_state = result.ml_state

        confidence = result.ml_confidence * 100

        self.ml_label.configure(
            text=(
                f"🤖 ML: {ml_state} "
                f"({confidence:.0f}% avg)"
            )
        )
