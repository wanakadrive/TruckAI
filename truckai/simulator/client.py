import carla


class CarlaClient:
    """
    Handles the connection between TruckAI and the CARLA simulator.
    """

    def __init__(
        self,
        host="localhost",
        port=2000,
        timeout=10.0,
        synchronous=True,
        fixed_delta_seconds=0.05,
    ):

        self.host = host
        self.port = port
        self.timeout = timeout

        self.synchronous = synchronous
        self.fixed_delta_seconds = fixed_delta_seconds

        self.client = None
        self.world = None
        self.original_settings = None

    def connect(self):
        """
        Connect to CARLA and optionally enable synchronous mode.
        """

        self.client = carla.Client(self.host, self.port)
        self.client.set_timeout(self.timeout)

        self.world = self.client.get_world()

        if self.synchronous:
            self.enable_synchronous_mode()

        return self.world

    def enable_synchronous_mode(self):
        """
        Enable deterministic simulation.
        """

        self.original_settings = self.world.get_settings()

        settings = self.world.get_settings()

        settings.synchronous_mode = True
        settings.fixed_delta_seconds = self.fixed_delta_seconds

        self.world.apply_settings(settings)

        print(
            f"[INFO] Synchronous mode enabled ({1/self.fixed_delta_seconds:.0f} Hz)"
        )

    def disable_synchronous_mode(self):
        """
        Restore the world's original settings.
        """

        if self.original_settings is not None:
            self.world.apply_settings(self.original_settings)

            print("[INFO] Synchronous mode disabled.")

    def tick(self):
        """
        Advance the simulator by one frame.
        """

        return self.world.tick()

    def get_snapshot(self):
        return self.world.get_snapshot()

    def get_world(self):
        return self.world

    def get_client(self):
        return self.client

    def get_map_name(self):
        if self.world is None:
            return None

        return self.world.get_map().name

    def get_traffic_manager(self, port=8000):
        tm = self.client.get_trafficmanager(port)

        if self.synchronous:
            tm.set_synchronous_mode(True)

        return tm
        
    def load_map(self, map_name):
        """
        Load a CARLA map.
        """

        print(f"[INFO] Loading map: {map_name}")

        self.client.load_world(map_name)

        self.world = self.client.get_world()

        if self.synchronous:
            self.enable_synchronous_mode()

        print("[INFO] Map loaded.")