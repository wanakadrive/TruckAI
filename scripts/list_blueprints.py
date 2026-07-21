from truckai.simulator.client import CarlaClient
from truckai.simulator.vehicle import VehicleManager


def main():

    simulator = CarlaClient()

    simulator.connect()

    manager = VehicleManager(simulator.get_world())

    manager.list_vehicle_blueprints()


if __name__ == "__main__":
    main()