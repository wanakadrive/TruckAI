from pathlib import Path
import csv

from PIL import Image

from torch.utils.data import Dataset


class TruckDataset(Dataset):
    """
    Loads every recorded observation from every episode.
    """

    def __init__(self, dataset_root="dataset", transform=None):

        self.dataset_root = Path(dataset_root)

        self.transform = transform

        self.samples = []

        self._build_index()

    def _build_index(self):
        """
        Build one master index containing every observation.
        """

        episodes = sorted(
            self.dataset_root.glob("episode_*")
        )

        for episode in episodes:

            csv_file = episode / "observations.csv"

            if not csv_file.exists():
                continue

            with open(csv_file, newline="") as f:

                reader = csv.DictReader(f)

                for row in reader:

                    row["episode_path"] = episode

                    self.samples.append(row)

        print(
            f"[INFO] Loaded {len(self.samples)} observations "
            f"from {len(episodes)} episodes."
        )

    def __len__(self):

        return len(self.samples)

    def __getitem__(self, index):

        sample = self.samples[index]

        episode = sample["episode_path"]

        left = Image.open(
            episode / "left" / sample["left_image"]
        ).convert("RGB")

        center = Image.open(
            episode / "center" / sample["center_image"]
        ).convert("RGB")

        right = Image.open(
            episode / "right" / sample["right_image"]
        ).convert("RGB")

        if self.transform is not None:

            left = self.transform(left)
            center = self.transform(center)
            right = self.transform(right)

        return {

            "left": left,
            "center": center,
            "right": right,

            "frame": int(sample["frame"]),

            "timestamp": float(sample["timestamp"]),

            "steering": float(sample["steering"]),

            "throttle": float(sample["throttle"]),

            "brake": float(sample["brake"]),

            "speed": float(sample["speed"]),

            "position": (
                float(sample["x"]),
                float(sample["y"]),
                float(sample["z"])
            ),

            "rotation": (
                float(sample["roll"]),
                float(sample["pitch"]),
                float(sample["yaw"])
            )

        }