import customtkinter as ctk


class CircularGauge(ctk.CTkCanvas):

    def __init__(self, parent, size=170, color="#00E676"):

        super().__init__(
            parent,
            width=size,
            height=size,
            bg="#061123",
            highlightthickness=0
        )

        self.size = size
        self.center = size / 2
        self.radius = size / 2 - 15

        self.color = color
        self.value = 0

        self.draw_gauge()

    def draw_gauge(self):

        self.delete("all")

        x1 = 15
        y1 = 15
        x2 = self.size - 15
        y2 = self.size - 15

        # Background ring
        self.create_arc(
            x1,
            y1,
            x2,
            y2,
            start=90,
            extent=-360,
            style="arc",
            outline="#2C3647",
            width=15
        )

        if self.value is None:
            self.create_text(self.center, self.center, text="—", fill="#9CA3AF",
                             font=("Segoe UI", 24, "bold"))
            return

        # Progress ring
        angle = (self.value / 100) * 360

        self.create_arc(
            x1,
            y1,
            x2,
            y2,
            start=90,
            extent=-angle,
            style="arc",
            outline=self.color,
            width=12
        )

        # Percentage
        self.create_text(
            self.center,
            self.center-8,
            text=f"{self.value}%",
            fill="white",
            font=("Segoe UI", 24, "bold")
        )

        # Status
        if self.value >= 80:
            status = "Excellent"
        elif self.value >= 60:
            status = "Good"
        elif self.value >= 40:
            status = "Warning"
        else:
            status = "Critical"

        self.create_text(
            self.center,
            self.center+18,
            text=status,
            fill="#9CA3AF",
            font=("Segoe UI", 11)
        )

    def set_value(self, target):
        if target is None:
            if getattr(self, "animation", None) is not None:
                self.after_cancel(self.animation)
                self.animation = None
            if self.value is not None:
                self.value = None
                self.draw_gauge()
            return
        self.target = round(target)
        if self.value is None:
            self.value = self.target
            self.draw_gauge()
            return
        if getattr(self, "animation", None) is None:
            self.animate()

    def animate(self):
        self.animation = None
        if self.value != self.target:
            self.value += 1 if self.target > self.value else -1
            self.draw_gauge()
            self.animation = self.after(10, self.animate)
