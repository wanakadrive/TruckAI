from pathlib import Path
import csv
import math


class RoadGraphBuilder:

    def __init__(self):

        self.points = []

    def load_dataset(self, dataset_root):

        dataset_root = Path(dataset_root)

        episodes = sorted(
            dataset_root.glob("episode_*")
        )

        for episode in episodes:

            csv_file = episode / "observations.csv"

            if not csv_file.exists():
                continue

            with open(csv_file, newline="") as f:

                reader = csv.DictReader(f)

                for row in reader:

                    self.points.append({

                        "x": float(row["x"]),

                        "y": float(row["y"]),

                        "yaw": float(row["yaw"]),

                        "episode": episode.name,

                        "frame": int(row["frame"])

                    })

        print(
            f"[INFO] Loaded {len(self.points)} trajectory points."
        )

    def build_graph(self):

        print("[INFO] Building road graph...")

        graph = []

        previous = None

        for point in self.points:

            if previous is not None:

                distance = math.sqrt(

                    (point["x"] - previous["x"]) ** 2 +

                    (point["y"] - previous["y"]) ** 2

                )

                graph.append({

                    "from": previous,

                    "to": point,

                    "distance": distance

                })

            previous = point

        print(

            f"[INFO] Created {len(graph)} graph edges."

        )

        return graph