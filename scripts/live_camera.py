import cv2
import time

from truckai.simulator.client import CarlaClient
from truckai.simulator.vehicle import VehicleManager
from truckai.simulator.sensors import SensorManager


def main():
    simulator = CarlaClient()
    simulator.connect()

    vehicles = VehicleManager(simulator.get_world())
    ego_truck = vehicles.spawn_ego_truck()

    sensors = SensorManager(simulator.get_world(), ego_truck)
    sensors.spawn_center_camera()

    print("[INFO] Press Q to quit.")

    try:
        while True:
            frame = sensors.get_latest_rgb_frame()

            if frame is not None:
                cv2.imshow("TruckAI - Center Camera", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

            time.sleep(0.01)

    finally:
        sensors.destroy()
        vehicles.destroy_ego_truck()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()