"""Filter brief display changes without modifying detector inputs or session data."""
from collections import deque
from dataclasses import replace
from statistics import median


class MonitorDisplay:
    def __init__(self):
        self.ears = deque(maxlen=5)
        self.scores = deque(maxlen=8)
        self.label = None
        self.reason = None
        self.candidate = None
        self.count = 0

    def update(self, result):
        if not result.face_detected:
            self.ears.clear()
            self.scores.clear()
            # Clear scores immediately. Only change the explanation after
            # three matching observations while tracking remains unavailable.
            if self.reason is None:
                self.reason = result.tracking
            if self.candidate != result.tracking:
                self.candidate = result.tracking
                self.count = 0
            self.count += 1
            if self.count >= 3:
                self.reason = self.candidate
            return replace(result, tracking=self.reason)

        self.candidate = None
        self.count = 0
        self.ears.append(result.ear)
        if result.ml_state != self.label:
            self.scores.clear()
            self.label = result.ml_state
        self.scores.append(result.ml_confidence)
        if self.reason is not None and len(self.ears) < 3 and not (
            result.is_drowsy or result.is_distracted
        ):
            return replace(result, face_detected=False, tracking=self.reason,
                           direction="UNKNOWN", ml_state="UNKNOWN", ml_confidence=0.0)

        self.reason = None
        return replace(result, ear=median(self.ears),
                       ml_confidence=sum(self.scores) / len(self.scores))
