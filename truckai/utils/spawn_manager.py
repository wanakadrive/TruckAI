import random


SPAWN_REGIONS = {

    "Town04": {

        "city": [
            339,
        ],

        "highway": [
            84,
        ],

    },

    "Town05": {

        "city": [
            215,
        ],

        "highway": [
            235,
        ],

    },

}


class SpawnManager:

    def __init__(self, world):

        self.world = world

        self.spawn_points = world.get_map().get_spawn_points()

        self.map_name = (
            world.get_map().name.split("/")[-1]
        )

        self.selected_region = None

    def choose_region(self):

        print("\n========== Spawn Region ==========")
        print("1. Random")
        print("2. City")
        print("3. Highway")

        while True:

            choice = input("\nChoice: ").strip()

            if choice == "1":
                self.selected_region = "random"
                return

            if choice == "2":
                self.selected_region = "city"
                return

            if choice == "3":
                self.selected_region = "highway"
                return

            print("Invalid choice.")

    def next_spawn(self):

        if self.selected_region == "random":

            return random.choice(self.spawn_points)

        regions = SPAWN_REGIONS.get(
            self.map_name,
            {}
        )

        indices = regions.get(
            self.selected_region,
            []
        )

        if not indices:

            print(
                "[WARNING] Region not defined. Using random spawn."
            )

            return random.choice(self.spawn_points)

        index = random.choice(indices)

        print(
            f"[INFO] Spawning at {self.map_name} "
            f"{self.selected_region} "
            f"(spawn {index})"
        )

        return self.spawn_points[index]