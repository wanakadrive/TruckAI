import cv2
import time

from truckai.simulator.client import CarlaClient
from truckai.simulator.vehicle import VehicleManager
from truckai.simulator.sensors import SensorManager
from truckai.ui.dashboard import Dashboard


def main():

    simulator = CarlaClient()
    simulator.connect()

    vehicles = VehicleManager(simulator.get_world())
    ego_truck = vehicles.spawn_ego_truck()

    sensors = SensorManager(simulator.get_world(), ego_truck)
    sensors.spawn_all_rgb_cameras()
    
    dashboard = Dashboard()
    

    print("[INFO] Press Q to quit.")

    try:
        previous_time = time.time()

        while True:

            current_time = time.time()

            fps = 1.0 / max(current_time - previous_time, 1e-6)

            previous_time = current_time

            frames = sensors.get_latest_frames()

            dashboard.update(
                frames,
                status={
                    "speed": 0.0,
                    "fps": fps,
                    "recording": False,
                },
            )

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    finally:

        sensors.destroy()
        vehicles.destroy_ego_truck()
        dashboard.close()
        simulator.disable_synchronous_mode()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()