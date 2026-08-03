import torch
from pathlib import Path
import csv

from PIL import Image

from torch.utils.data import Dataset

SEQUENCE_LENGTH = 5

class TruckDataset(Dataset):
    """
    Loads every recorded observation from every episode.
    """

    def __init__(self, dataset_root="dataset", transform=None):

        self.dataset_root = Path(dataset_root)

        self.transform = transform

        self.sequences = []

        self._build_index()

    def _build_index(self):
        """
        Build temporal sequences from every episode.
        """

        episodes = sorted(
            self.dataset_root.glob("episode_*")
        )

        for episode in episodes:

            csv_file = episode / "observations.csv"

            if not csv_file.exists():
                continue

            episode_samples = []

            with open(csv_file, newline="") as f:

                reader = csv.DictReader(f)

                for row in reader:

                    row["episode_path"] = episode

                    episode_samples.append(row)

            if len(episode_samples) < SEQUENCE_LENGTH:
                continue

            for i in range(
                SEQUENCE_LENGTH - 1,
                len(episode_samples)
            ):

                sequence = episode_samples[
                    i - SEQUENCE_LENGTH + 1 : i + 1
                ]

                self.sequences.append(sequence)

        print(

            f"[INFO] Loaded {len(self.sequences)} temporal sequences "

            f"from {len(episodes)} episodes."

        )

    def __len__(self):

         return len(self.sequences)

    def __getitem__(self, index):

        sequence = self.sequences[index]

        left_sequence = []
        center_sequence = []
        right_sequence = []
        speed_sequence = []

        for sample in sequence:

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

            left_sequence.append(left)
            center_sequence.append(center)
            right_sequence.append(right)

            speed_sequence.append(
                float(sample["speed"])
            )

    
        target = sequence[-1]

        return {

            "left": torch.stack(left_sequence),

            "center": torch.stack(center_sequence),

            "right": torch.stack(right_sequence),

            "speed": torch.tensor(
                speed_sequence,
                dtype=torch.float32
            ),

            "steering": float(target["steering"]),
    
            "throttle": float(target["throttle"]),
    
            "brake": float(target["brake"]),
    
            "frame": int(target["frame"]),
    
            "timestamp": float(target["timestamp"])

        }