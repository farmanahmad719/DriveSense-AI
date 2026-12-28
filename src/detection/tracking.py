"""Validate visible features and calibrate rule thresholds per input source."""
from collections import deque
from math import dist, isfinite
from statistics import median

import cv2
import numpy as np

from src.utils.eye_utils import (
    LEFT_EYE, RIGHT_EYE, MOUTH, calculate_ear, calculate_mar, landmarks_to_pixels,
)


def prepare_frame(frame):
    """Apply bounded gamma correction and local contrast only to dim inputs."""
    gray = cv2.cvtColor(cv2.resize(frame, (80, 60)), cv2.COLOR_BGR2GRAY)
    brightness = float(gray.mean())
    if brightness >= 70 or gray.std() < 1:
        return frame, brightness < 70
    gamma = max(0.4, np.log(85 / 255) / np.log(max(brightness, 1) / 255))
    lut = np.rint(255 * (np.arange(256) / 255) ** gamma).astype(np.uint8)
    ycc = cv2.cvtColor(cv2.LUT(frame, lut), cv2.COLOR_BGR2YCrCb)
    ycc[:, :, 0] = cv2.createCLAHE(clipLimit=1.6).apply(ycc[:, :, 0])
    return cv2.cvtColor(ycc, cv2.COLOR_YCrCb2BGR), True


def visible_features(frame, face):
    """Reject cropped, degenerate or obscured landmarks before computing ratios."""
    h, w = frame.shape[:2]
    groups = []
    for indices in (LEFT_EYE, RIGHT_EYE, MOUTH):
        points = [face.landmark[i] for i in indices]
        if not all(0 <= p.x < 1 and 0 <= p.y < 1 for p in points):
            return None
        groups.append(landmarks_to_pixels(points, w, h))

    left, right, mouth = groups
    if dist(mouth[0], mouth[1]) < 8:
        return None
    for eye in (left, right):
        width = dist(eye[0], eye[3])
        if width < 8:
            return None
        # Reflections and opaque covers can leave plausible mesh coordinates.
        x, y = ((a + b) // 2 for a, b in zip(eye[0], eye[3]))
        r = int(width * 0.35)
        patch = frame[max(0, y-r):y+r, max(0, x-r):x+r]
        gray = cv2.cvtColor(patch, cv2.COLOR_BGR2GRAY)
        if gray.std() < 4 or (gray >= 250).mean() > 0.55:
            return None

    a, b = calculate_ear(left), calculate_ear(right)
    if max(a, b) > 0.65 or abs(a - b) > 0.16:
        return None
    return groups, (a + b) / 2, calculate_mar(mouth)


class Calibration:
    """Use a stable near-frontal window. Never transform the model's raw inputs."""

    def __init__(self, max_yaw=22):
        self.max_yaw = max_yaw
        self.samples = deque(maxlen=24)
        self.offset = None
        self.eye_threshold = None
        self.recent = deque(maxlen=3)

    def interrupted(self):
        self.samples.clear()
        self.recent.clear()

    def update(self, pose, ear):
        pitch, yaw, roll = pose
        if self.offset is None:
            if abs(pitch) <= 15 and abs(yaw) <= self.max_yaw and abs(roll) <= 20 and 0.21 <= ear <= 0.45:
                self.samples.append((pitch, yaw, ear))
                if len(self.samples) == self.samples.maxlen:
                    p, y, eyes = zip(*self.samples)
                    # Allow two isolated landmark outliers in the near-forward window.
                    center = (median(p), median(y), median(eyes))
                    stable = sum(
                        abs(a - center[0]) <= 4 and abs(b - center[1]) <= 4
                        and abs(c - center[2]) <= 0.04
                        for a, b, c in self.samples
                    )
                    if stable >= 22:
                        self.offset = (max(-6, min(6, center[0])), max(-8, min(8, center[1])))
                        self.eye_threshold = max(0.18, min(0.25, center[2] * 0.75))
            else:
                self.samples.clear()

        self.recent.append((pitch, yaw))
        dp, dy = self.offset or (0, 0)
        p, y = zip(*self.recent)
        return median(p) - dp, median(y) - dy


def valid_pose(pose):
    return pose is not None and all(isfinite(v) for v in pose) and all(
        abs(v) <= limit for v, limit in zip(pose, (75, 85, 65))
    )
