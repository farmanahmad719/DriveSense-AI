import cv2
import time
from src.engine.detection_result import DetectionResult

from src.camera.camera import CameraManager
from src.detection.face_detector import FaceDetector
from src.blink.blink_detector import BlinkDetector
from src.drowsiness.drowsiness_detector import DrowsinessDetector
from src.alerts.alarm import AlarmManager
from src.yawn.yawn_detector import YawnDetector
from src.scoring.fatigue_score import FatigueScore
from src.head_pose.head_pose_estimator import HeadPoseEstimator
from src.distraction.distraction_detector import DistractionDetector
from src.reports.report_generator import ReportGenerator
from src.logger.session_logger import SessionLogger
from src.utils.video_writer import VideoWriterManager
from src.utils.screenshot_manager import ScreenshotManager
from src.utils.eye_utils import draw_eye_points
from src.detection.tracking import Calibration


def main():
    print("\n========== DriveSense AI ==========")
    print("1. Live Camera")
    print("2. Recorded Video")

    choice = input("\nSelect source (1/2): ")

    if choice == "1":

        source = 0

    elif choice == "2":

        source = input("Enter video path: ")

    else:

        print("Invalid choice")
        return
    camera = CameraManager()
    detector = FaceDetector()
    calibration = Calibration(max_yaw=14)
    blink_detector = BlinkDetector()
    drowsiness_detector = DrowsinessDetector()
    alarm = AlarmManager()
    yawn_detector = YawnDetector()
    fatigue_score = FatigueScore()
    head_pose_estimator = HeadPoseEstimator()
    distraction_detector = DistractionDetector()
    logger = SessionLogger()
    report_generator = ReportGenerator()
    screenshot_manager = ScreenshotManager()
    video_writer = VideoWriterManager()

    previous_drowsy = False
    previous_distracted = False

    try:
        camera.open_camera(source)
    except RuntimeError as error:
        print(error)
        return

    video_writer.initialize(
        camera.get_width(),
        camera.get_height(),
        camera.get_fps(),
    )

    previous_time = time.perf_counter()
    history = []

    while True:

        ret, frame = camera.read_frame()

        if not ret:

            if choice == "2":
                print("Video completed.")
            else:
                print("Failed to read frame.")

            break
        results = detector.detect_faces(frame)

        features, tracking = detector.measure(results, head_pose_estimator)
        if features is not None:
            points, ear, mar, pose = features
            left_eye_pixels, right_eye_pixels, mouth_pixels = points
            pitch, yaw = calibration.update(pose, ear)
            roll = pose[2]
            if calibration.eye_threshold is not None:
                drowsiness_detector.ear_threshold = calibration.eye_threshold
                tracking = "Calibrated"
            direction = "FORWARD"

            if yaw < -15:
                direction = "LEFT"

            elif yaw > 15:
                direction = "RIGHT"

            elif pitch < -15:
                direction = "UP"

            elif pitch > 15:
                direction = "DOWN"
            is_distracted = distraction_detector.update(direction, camera.video_time())
            if is_distracted and not previous_distracted:
                logger.log(
                    "DISTRACTION",
                    f"Driver looking {direction}"
                )
                screenshot_manager.save(frame, "distracted")

            if not is_distracted and previous_distracted:
                logger.log(
                    "FOCUSED",
                    "Driver looking forward again"
                )

            previous_distracted = is_distracted


            blink_detector.update(ear)

            is_drowsy = drowsiness_detector.update(ear)
            if is_drowsy and not previous_drowsy:
                logger.log("DROWSINESS", "Driver became drowsy")
                screenshot_manager.save(frame, "drowsy")

            if not is_drowsy and previous_drowsy:
                logger.log("ALERT", "Driver became alert again")

            previous_drowsy = is_drowsy

            is_yawning = yawn_detector.update(mar)
            score = fatigue_score.update(
                is_drowsy,
                yawn_detector.total_yawns
        )       
            history.append(DetectionResult(
                frame=None, face_detected=True, ear=ear, mar=mar,
                blink_count=blink_detector.total_blinks,
                yawn_count=yawn_detector.total_yawns, fatigue_score=score,
                is_drowsy=is_drowsy, is_distracted=is_distracted,
            ))
            if is_drowsy or is_distracted:
                alarm.play_alarm()
            else:
                alarm.stop_alarm()

            frame = draw_eye_points(frame, left_eye_pixels)
            frame = draw_eye_points(frame, right_eye_pixels)
            frame = draw_eye_points(frame, mouth_pixels)

        else:

            alarm.stop_alarm()
            calibration.interrupted()
            distraction_detector.reset()
            blink_detector.frame_counter = 0
            drowsiness_detector.closed_eye_frames = 0
            drowsiness_detector.is_drowsy = False
            yawn_detector.open_mouth_frames = 0
            yawn_detector.is_yawning = False
            previous_drowsy = previous_distracted = False
            is_drowsy = is_distracted = False
            ear = mar = pitch = yaw = roll = 0.0
            score = direction = "N/A"

        # Render current landmarks independently of eye and pose validity.
        frame = detector.draw_landmarks(frame, results)
        current_time = time.perf_counter()
        fps = 1 / max(current_time - previous_time, 1e-6)
        previous_time = current_time

        cv2.putText(
            frame,
            f"FPS: {int(fps)}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 255, 0),
            2,
        )

        cv2.putText(
            frame,
            f"EAR: {ear:.2f}",
            (20, 80),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (255, 255, 0),
            2,
        )
        cv2.putText(
            frame,
            f"MAR: {mar:.2f}",
            (20, 200),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (255, 255, 0),
             2,
        )
             

        cv2.putText(
            frame,
            f"Blinks: {blink_detector.total_blinks}",
            (20, 120),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 0, 255),
            2,
        )

        status = "DROWSY" if is_drowsy else "ALERT"

        if features is None:
            status = tracking.upper()

        color = (0, 0, 255) if is_drowsy else (0, 255, 0)

        cv2.putText(
            frame,
            f"Status: {status}",
            (20, 160),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            color,
            2,
        )
        cv2.putText(
            frame,
            f"Yawns: {yawn_detector.total_yawns}",
            (20, 240),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (255, 0, 255),
            2,
        )
        cv2.putText(
            frame,
            f"Fatigue Score: {score}",
            (20, 280),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 165, 255),
            2,
        )
        cv2.putText(
            frame,
            f"Pitch: {pitch:.1f}",
            (20, 320),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 255),
            2,
        )

        cv2.putText(
            frame,
            f"Yaw: {yaw:.1f}",
            (20, 360),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 255),
            2,
        )

        cv2.putText(
            frame,
            f"Roll: {roll:.1f}",
            (20, 400),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 255),
            2,
        )
        cv2.putText(
            frame,
            f"Head: {direction}",
            (20, 440),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 255, 255),
            2,
        )
        cv2.putText(
            frame,
            f"Distracted: {'YES' if is_distracted else 'NO'}",
            (20, 480),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 0, 255) if is_distracted else (0, 255, 0),
            2,
        )
        if is_drowsy:
            cv2.rectangle(
                frame,
                (0, 0),
                (frame.shape[1], 60),
                (0, 0, 255),
                -1,
            )

            cv2.putText(
                frame,
                "WARNING: DRIVER DROWSY",
                (50, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (255, 255, 255),
                3,
            )

        elif is_distracted:
            cv2.rectangle(
                frame,
                (0, 0),
                (frame.shape[1], 60),
                (0, 0, 255),
                -1,
            )

            cv2.putText(
                frame,
                "WARNING: DRIVER DISTRACTED",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (255, 255, 255),
                3,
            )
            
        if detector.low_light:
            tracking += " | Low light"
        cv2.putText(frame, tracking, (20, 60), cv2.FONT_HERSHEY_SIMPLEX,
                    0.55, (0, 220, 255), 1)
        video_writer.write(frame)
        cv2.imshow("DriveSense AI", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    alarm.stop_alarm()
    video_writer.release()
    camera.release_camera()
    cv2.destroyAllWindows()

    print("\n========== SESSION LOG ==========\n")

    for log in logger.get_logs():
        print(log)

    logger.save_to_csv()
    report = report_generator.generate_pdf(history)
    print(f"Report saved to {report}" if report else "No face samples to report.")


if __name__ == "__main__":
    main()
