import random


class SpawnManager:
    """
    Cycles through every spawn point before reshuffling.
    """

    def __init__(self, world):

        self.world = world

        self.spawn_points = world.get_map().get_spawn_points()

        if not self.spawn_points:
            raise RuntimeError("No spawn points found.")

        self.indices = list(range(len(self.spawn_points)))

        random.shuffle(self.indices)

        self.current = 0

    def next_spawn(self):

        if self.current >= len(self.indices):

            random.shuffle(self.indices)

            self.current = 0

            print("[INFO] Spawn list reshuffled.")

        spawn = self.spawn_points[
            self.indices[self.current]
        ]

        self.current += 1

        return spawn

    def reset(self):

        random.shuffle(self.indices)

        self.current = 0