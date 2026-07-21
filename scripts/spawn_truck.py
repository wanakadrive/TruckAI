from truckai.simulator.client import CarlaClient
from truckai.simulator.vehicle import VehicleManager


def main():

    simulator = CarlaClient()

    simulator.connect()

    print(f"[INFO] Connected to {simulator.get_map_name()}")

    vehicles = VehicleManager(
        simulator.get_world()
    )

    truck = vehicles.spawn_ego_truck()

    print("[INFO] TruckAI is ready.")

    input("\nPress ENTER to destroy the truck...")

    vehicles.destroy_ego_truck()


if __name__ == "__main__":
    main()