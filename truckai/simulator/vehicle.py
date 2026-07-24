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

    def __init__(
        self,
        world,
        traffic_manager=None,
        spawn_manager=None
    ):

        self.world = world

        self.blueprint_library = world.get_blueprint_library()

        self.traffic_manager = traffic_manager

        self.spawn_manager = spawn_manager

        self.ego_truck = None

        self.npc_vehicles = []

    def spawn_ego_truck(self):
        """
        Spawn the main autonomous truck.
        """

        blueprint = self.blueprint_library.find(
            self.EGO_TRUCK_BLUEPRINT
        )

        # --------------------------------------------------
        # Spawn using SpawnManager (preferred)
        # --------------------------------------------------
        if self.spawn_manager is not None:
    
            max_attempts = 20

            for _ in range(max_attempts):

                spawn_point = self.spawn_manager.next_spawn()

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
                f"Unable to spawn ego truck after {max_attempts} attempts."
            )

        # --------------------------------------------------
        # Fallback (works without SpawnManager)
        # --------------------------------------------------
        spawn_points = self.world.get_map().get_spawn_points()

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

    def spawn_npc_vehicles(self, amount, seed=None):
        """
        Spawn NPC traffic vehicles.
        """
        if seed is not None:
            random.seed(seed)

        spawn_points = self.world.get_map().get_spawn_points()

        random.shuffle(spawn_points)

        vehicle_blueprints = self.blueprint_library.filter("vehicle.*")

        # Vehicles we don't want in the dataset
        EXCLUDED_KEYWORDS = [
            "bike",
            "bicycle",
            "crossbike",
            "omafiets",
            "century",
            "ninja",
            "harley",
            "vespa",
            "yzf",
            "zx125",
            "microlino",
            "firetruck",
            "ambulance",
        ]

        filtered_blueprints = []

        for bp in vehicle_blueprints:

            if bp.id == self.EGO_TRUCK_BLUEPRINT:
                continue

            blueprint_name = bp.id.lower()

            if any(keyword in blueprint_name for keyword in EXCLUDED_KEYWORDS):
                continue

            filtered_blueprints.append(bp)

        vehicle_blueprints = filtered_blueprints

        spawned = 0

        for spawn_point in spawn_points:

            if spawned >= amount:
                break

            blueprint = random.choice(vehicle_blueprints)

            vehicle = self.world.try_spawn_actor(
                blueprint,
                spawn_point
            )

            if vehicle is None:
                continue

            if hasattr(self, "traffic_manager") and self.traffic_manager is not None:
                vehicle.set_autopilot(True, self.traffic_manager.get_port())
            else:
                vehicle.set_autopilot(True)

            self.npc_vehicles.append(vehicle)

            spawned += 1

        print(
            f"[INFO] Spawned {spawned}/{amount} NPC vehicles."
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
        
    def destroy_npc_vehicles(self):
        """
        Destroy every spawned NPC vehicle.
        """

        print("[INFO] Destroying NPC vehicles...")

        for vehicle in self.npc_vehicles:

            if vehicle.is_alive:
                vehicle.destroy()

        self.npc_vehicles.clear()

        print("[INFO] NPC vehicles destroyed.")

    