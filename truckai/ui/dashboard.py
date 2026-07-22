import cv2
import numpy as np


class Dashboard:

    def __init__(self):

        self.window_name = "TruckAI Dashboard"

    def update(self, frames, status=None):
        """
        Display the dashboard.

        frames: dictionary containing camera images
        status: dictionary containing telemetry
        """

        left = frames.get("left_rgb")
        center = frames.get("center_rgb")
        right = frames.get("right_rgb")

        if left is None or center is None or right is None:
            return

        # Combine the three camera images
        top_row = np.hstack((left, center, right))

        dashboard = top_row.copy()

        # Status bar
        status_bar = np.zeros((80, dashboard.shape[1], 3), dtype=np.uint8)

        if status is None:
            status = {}

        speed = status.get("speed", 0.0)
        fps = status.get("fps", 0.0)
        recording = status.get("recording", False)

        cv2.putText(
            status_bar,
            f"Speed: {speed:.1f} km/h",
            (20, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2,
        )

        cv2.putText(
            status_bar,
            f"FPS: {fps:.1f}",
            (350, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2,
        )

        cv2.putText(
            status_bar,
            f"Recording: {'ON' if recording else 'OFF'}",
            (600, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0) if recording else (0, 0, 255),
            2,
        )

        dashboard = np.vstack((dashboard, status_bar))

        cv2.imshow(self.window_name, dashboard)

    def close(self):
        cv2.destroyWindow(self.window_name)