import carla


class CarlaClient:
    """
    Handles the connection between TruckAI and the CARLA simulator.
    """

    def __init__(self, host="localhost", port=2000, timeout=10.0):
        self.host = host
        self.port = port
        self.timeout = timeout

        self.client = None
        self.world = None

    def connect(self):
        """
        Connect to the CARLA simulator.
        """
        self.client = carla.Client(self.host, self.port)
        self.client.set_timeout(self.timeout)

        self.world = self.client.get_world()

        return self.world

    def get_world(self):
        return self.world

    def get_client(self):
        return self.client

    def get_map_name(self):
        if self.world is None:
            return None

        return self.world.get_map().name
        
    def get_traffic_manager(self, port=8000):
        return self.client.get_trafficmanager(port)