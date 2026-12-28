import time

import config


class DistractionDetector:

    def __init__(self):
        self.reset()

    def reset(self):
        self.start_time = None
        self.direction = None
        self.is_distracted = False

    def update(self, direction, now=None):
        if direction not in ("LEFT", "RIGHT", "UP", "DOWN"):
            self.reset()
            return False

        now = time.monotonic() if now is None else now
        if direction != self.direction:
            self.start_time = now
            self.direction = direction

        threshold = (config.DISTRACTION_LEFT_RIGHT_TIME if direction in ("LEFT", "RIGHT")
                     else config.DISTRACTION_UP_DOWN_TIME)
        self.is_distracted = now - self.start_time >= threshold
        return self.is_distracted
