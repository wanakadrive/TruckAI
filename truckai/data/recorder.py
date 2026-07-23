from pathlib import Path
from datetime import datetime
from time import perf_counter
import csv
import json
import cv2
from truckai.data.observation import Observation


class DatasetRecorder:

    def __init__(self, dataset_root="dataset"):

        self.dataset_root = Path(dataset_root)
        self.dataset_root.mkdir(exist_ok=True)

        self.recording = False
        self.frame = 0

        self.episode_path = None
        self.csv_file = None
        self.csv_writer = None
        
        self.start_time = None
        self.end_time = None
        self.frames_recorded = 0

    def start_episode(self, metadata=None):

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        self.episode_path = self.dataset_root / f"episode_{timestamp}"

        self.episode_path.mkdir()

        (self.episode_path / "left").mkdir()
        (self.episode_path / "center").mkdir()
        (self.episode_path / "right").mkdir()

        episode_metadata = {
            "created": timestamp,
            "version": "0.1",
            "camera_count": 3,
            "camera_resolution": [960, 540],
            "camera_fps": 20,
            "fixed_delta_seconds": 0.05,
        }

        if metadata is not None:
            episode_metadata.update(metadata)

        with open(self.episode_path / "metadata.json", "w") as f:
            json.dump(episode_metadata, f, indent=4)

        self.csv_file = open(
            self.episode_path / "observations.csv",
            "w",
            newline=""
        )

        self.csv_writer = csv.writer(self.csv_file)

        self.csv_writer.writerow([
            "frame",
            "timestamp",
            "left_image",
            "center_image",
            "right_image",
            "steering",
            "throttle",
            "brake",
            "speed",
            "x",
            "y",
            "z",
            "roll",
            "pitch",
            "yaw"
        ])

        self.frame = 0
        self.recording = True
        
        from time import perf_counter

        self.start_time = perf_counter()
        self.frames_recorded = 0

        print(f"[INFO] Recording episode: {self.episode_path.name}")

    def record(self, observation: Observation):

        if not self.recording:
            return

        filename = f"{observation.frame:06d}.jpg"

        cv2.imwrite(
            str(self.episode_path / "left" / filename),
            observation.left_image
        )

        cv2.imwrite(
            str(self.episode_path / "center" / filename),
            observation.center_image
        )

        cv2.imwrite(
            str(self.episode_path / "right" / filename),
            observation.right_image
        )

        self.csv_writer.writerow([
            observation.frame,
            observation.timestamp,
            filename,
            filename,
            filename,
            observation.steering,
            observation.throttle,
            observation.brake,
            observation.speed,
            observation.x,
            observation.y,
            observation.z,
            observation.roll,
            observation.pitch,
            observation.yaw
        ])
        
        self.frames_recorded += 1


    from time import perf_counter

    def stop(self):

        if not self.recording:
            return

        self.end_time = perf_counter()

        duration = self.end_time - self.start_time

        if self.csv_file is not None:
            self.csv_file.close()

        self.recording = False

        average_fps = (
            self.frames_recorded / duration
            if duration > 0
            else 0
        )

        print("\n========== Episode Summary ==========")
        print(f"Frames Recorded : {self.frames_recorded}")
        print(f"Duration        : {duration:.2f} seconds")
        print(f"Average FPS     : {average_fps:.2f}")
        print(f"Dataset Folder  : {self.episode_path}")
        print("=====================================\n")