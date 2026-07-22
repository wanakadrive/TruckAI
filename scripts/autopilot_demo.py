import cv2
import time

from truckai.simulator.client import CarlaClient
from truckai.simulator.vehicle import VehicleManager
from truckai.simulator.sensors import SensorManager
from truckai.ui.dashboard import Dashboard


def main():

    simulator = CarlaClient()
    simulator.connect()

    world = simulator.get_world()
    traffic_manager = simulator.get_traffic_manager()

    # Spawn truck
    vehicles = VehicleManager(world)
    ego_truck = vehicles.spawn_ego_truck()

    # Enable autopilot
    vehicles.enable_autopilot(traffic_manager)

    # Drive slightly faster than the speed limit
    traffic_manager.vehicle_percentage_speed_difference(
        ego_truck,
        -10
    )

    # Spawn cameras
    sensors = SensorManager(world, ego_truck)
    sensors.spawn_all_rgb_cameras()

    # Dashboard
    dashboard = Dashboard()

    previous_time = time.time()

    print("[INFO] Autopilot running.")
    print("[INFO] Press Q to quit.")

    try:

        while True:

            current_time = time.time()

            fps = 1.0 / max(current_time - previous_time, 1e-6)
            previous_time = current_time

            velocity = ego_truck.get_velocity()

            speed = (
                velocity.x ** 2 +
                velocity.y ** 2 +
                velocity.z ** 2
            ) ** 0.5 * 3.6

            frames = sensors.get_latest_frames()

            dashboard.update(
                frames,
                status={
                    "speed": speed,
                    "fps": fps,
                    "recording": False,
                },
            )

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

            time.sleep(0.001)

    finally:

        print("[INFO] Cleaning up...")

        vehicles.disable_autopilot()

        sensors.destroy()

        vehicles.destroy_ego_truck()

        dashboard.close()

        cv2.destroyAllWindows()

        print("[INFO] Shutdown complete.")


if __name__ == "__main__":
    main()