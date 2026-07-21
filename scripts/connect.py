from truckai.simulator.client import CarlaClient


def main():
    simulator = CarlaClient()

    simulator.connect()

    print("Connected successfully!")
    print("Current map:", simulator.get_map_name())


if __name__ == "__main__":
    main()