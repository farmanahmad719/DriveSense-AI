import time

import cv2
from ultralytics import YOLO

import config


class PhoneDetector:

    def __init__(self):

        self.model = YOLO(
            config.YOLO_MODEL_PATH
        )

        # Number of consecutive frames
        # required to confirm phone detection
        self.required_frames = 3

        self.reset()

    def reset(self):
        self.detected_frames = 0
        self.previous_view = None
        self.last_inference = 0
        self.inference_cost = 0

    def scheduled_detect(self, frame):
        """Skip at most one quiet frame when inference exceeds a 30 FPS budget."""
        view = cv2.resize(frame, (64, 48), interpolation=cv2.INTER_AREA)
        now = time.monotonic()
        if (self.previous_view is not None and not self.detected_frames
                and self.inference_cost > 1 / 30 and now - self.last_inference < 0.15
                and cv2.absdiff(view, self.previous_view).max() < 18):
            self.previous_view = None
            return None

        self.previous_view = view
        self.last_inference = now
        result = self.detect(frame)
        self.inference_cost = time.monotonic() - now
        return result

    # ==================================================

    def detect(self, frame):

        results = self.model(
            frame,
            conf=config.PHONE_CONFIDENCE,
            verbose=False
        )

        phone_detected = False

        phone_confidence = 0.0

        phone_bbox = None

        # ----------------------------------------------

        for result in results:

            for box in result.boxes:

                class_id = int(
                    box.cls[0]
                )

                class_name = self.model.names[
                    class_id
                ]

                confidence = float(
                    box.conf[0]
                )

                # ----------------------------------
                # Check phone
                # ----------------------------------

                if class_name == "cell phone":

                    phone_detected = True

                    # Keep highest confidence
                    if confidence > phone_confidence:

                        phone_confidence = confidence

                        coordinates = box.xyxy[0].tolist()

                        phone_bbox = tuple(
                            map(
                                int,
                                coordinates
                            )
                        )

        # ==================================================
        # TEMPORAL CONFIRMATION
        # ==================================================

        if phone_detected:

            self.detected_frames += 1

        else:

            self.detected_frames = 0

        confirmed_phone = (

            self.detected_frames
            >= self.required_frames
        )

        # ==================================================

        return {

            "detected": confirmed_phone,

            "confidence": phone_confidence,

            "bbox": phone_bbox

        }