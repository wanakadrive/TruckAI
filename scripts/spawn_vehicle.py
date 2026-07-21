from truckai.simulator.client import CarlaClient
from truckai.simulator.vehicle import VehicleManager


def main():

    simulator = CarlaClient()

    simulator.connect()

    print("Connected!")

    vehicle_manager = VehicleManager(
        simulator.get_world()
    )

    vehicle = vehicle_manager.spawn_vehicle()

    if vehicle is None:
        print("Failed to spawn vehicle.")
        return

    print("Vehicle spawned!")

    input("Press ENTER to destroy the vehicle...")

    vehicle_manager.destroy()


if __name__ == "__main__":
    main()