import cv2
import numpy as np


class Dashboard:

    def __init__(self):

        self.window_name = "TruckAI Dashboard"

    def update(self, frames, status=None):
        """
        Display dashboard.
        """

        left = frames.get("left_rgb")
        center = frames.get("center_rgb")
        right = frames.get("right_rgb")

        if left is None or center is None or right is None:
            return

        top_row = np.hstack((left, center, right))

        dashboard = top_row.copy()

        status_bar = np.zeros(
            (150, dashboard.shape[1], 3),
            dtype=np.uint8
        )

        if status is None:
            status = {}

        speed = status.get("speed", 0.0)
        fps = status.get("fps", 0.0)
        recording = status.get("recording", False)

        steering = status.get("steering", 0.0)
        throttle = status.get("throttle", 0.0)
        brake = status.get("brake", 0.0)
        
        cv2.putText(
            status_bar,
            f"Steer: {steering:+.3f}",
            (20, 60),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (255,255,255),
            2
        )

        cv2.putText(
            status_bar,
            f"Throttle: {throttle:.2f}",
          (250,60),
          cv2.FONT_HERSHEY_SIMPLEX,
          0.6,
          (255,255,255),
          2
        )

        cv2.putText(
          status_bar,
          f"Brake: {brake:.2f}",
          (520,60),
          cv2.FONT_HERSHEY_SIMPLEX,
          0.6,
          (255,255,255),
          2
        )

        cv2.putText(
            status_bar,
            f"Speed: {speed:.1f} km/h",
            (20, 35),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255,255,255),
            2,
        )

        cv2.putText(
            status_bar,
            f"FPS: {fps:.1f}",
            (350,35),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255,255,255),
            2,
        )

        cv2.putText(
            status_bar,
            f"Recording: {'ON' if recording else 'OFF'}",
            (600,35),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0,255,0) if recording else (0,0,255),
            2,
        )

        cv2.putText(
            status_bar,
            f"NN Steering : {steering:+.3f}",
            (20,95),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0,255,255),
            2,
        )

        cv2.putText(
            status_bar,
            f"NN Throttle : {throttle:.3f}",
            (420,95),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0,255,255),
            2,
        )

        cv2.putText(
            status_bar,
            f"NN Brake : {brake:.3f}",
            (820,95),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0,255,255),
            2,
        )

        dashboard = np.vstack((dashboard, status_bar))

        cv2.imshow(
            self.window_name,
            dashboard
        )
    def close(self):
        cv2.destroyWindow(self.window_name)