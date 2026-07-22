import random

import carla


class VehicleManager:
    """
    Manages all vehicle operations inside the CARLA simulator.

    Responsibilities:
    - Spawn the ego truck
    - Destroy the ego truck
    - Return the current ego truck

    Future responsibilities:
    - Spawn NPC vehicles
    - Apply vehicle controls
    - Reset vehicle state
    """

    EGO_TRUCK_BLUEPRINT = "vehicle.carlamotors.european_hgv"

    def __init__(self, world):
        self.world = world
        self.blueprint_library = world.get_blueprint_library()
        self.ego_truck = None

    def spawn_ego_truck(self):
        """
        Spawn the main autonomous truck.
        """

        blueprint = self.blueprint_library.find(
            self.EGO_TRUCK_BLUEPRINT
        )

        spawn_points = self.world.get_map().get_spawn_points()

        if not spawn_points:
            raise RuntimeError("No spawn points found on this map.")

        random.shuffle(spawn_points)

        for spawn_point in spawn_points:

            truck = self.world.try_spawn_actor(
                blueprint,
                spawn_point
            )

            if truck is not None:
                self.ego_truck = truck

                print("[INFO] Ego truck spawned successfully.")
                print(f"[INFO] Blueprint: {blueprint.id}")

                return self.ego_truck

        raise RuntimeError(
            "Unable to spawn ego truck. All spawn points are occupied."
        )

    def get_ego_truck(self):
        """
        Return the current ego truck.
        """

        return self.ego_truck

    def enable_autopilot(self, traffic_manager=None):
        """
        Enable CARLA autopilot.
        """

        if self.ego_truck is None:
            raise RuntimeError("Ego truck has not been spawned.")

        if traffic_manager is not None:
            port = traffic_manager.get_port()
            self.ego_truck.set_autopilot(True, port)
        else:
            self.ego_truck.set_autopilot(True)

        print("[INFO] Autopilot enabled.")


    def disable_autopilot(self):
        """
        Disable CARLA autopilot.
        """

        if self.ego_truck is not None:
            self.ego_truck.set_autopilot(False)

        print("[INFO] Autopilot disabled.")

    def destroy_ego_truck(self):
        """
        Destroy the ego truck safely.
        """

        if self.ego_truck is not None:

            print("[INFO] Destroying ego truck...")

            self.ego_truck.destroy()

            self.ego_truck = None

            print("[INFO] Ego truck destroyed.")