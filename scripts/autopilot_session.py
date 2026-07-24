import cv2
import time

from truckai.data.recorder import DatasetRecorder
from truckai.data.observation import Observation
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
    vehicles = VehicleManager(
        world,
        traffic_manager
    )
    ego_truck = vehicles.spawn_ego_truck()

    vehicles.enable_autopilot(traffic_manager)

    traffic_manager.vehicle_percentage_speed_difference(
        ego_truck,
        -10
    )

    # Spawn cameras
    sensors = SensorManager(world, ego_truck)
    sensors.spawn_all_rgb_cameras()

    print("[INFO] Warming up simulation...")

    # Let CARLA run for 1 second (20 ticks)
    for _ in range(20):
        simulator.tick()

    print("[INFO] Waiting for synchronized camera frames...")

    sensor_frame = None

    while sensor_frame is None:

        simulator.tick()

        sensor_frame = sensors.get_synchronized_frames()

    print("[INFO] Cameras synchronized.")

    dashboard = Dashboard()

    recorder = DatasetRecorder()
    recorder.start_episode(
        metadata={
            "map": simulator.get_map_name()
        }
    )

    previous_time = time.time()

    print("[INFO] Autopilot running.")
    print("[INFO] Press Q to quit.")

    try:

        while True:

            # Advance simulator exactly one tick
            simulator.tick()

            snapshot = simulator.get_snapshot()

            frame = snapshot.frame
            timestamp = snapshot.timestamp.elapsed_seconds

            current_time = time.time()

            fps = 1.0 / max(current_time - previous_time, 1e-6)
            previous_time = current_time

            velocity = ego_truck.get_velocity()

            speed = (
                velocity.x ** 2 +
                velocity.y ** 2 +
                velocity.z ** 2
            ) ** 0.5 * 3.6

            sensor_frame = sensors.get_synchronized_frames()

            if sensor_frame is None:
                continue
            


            transform = ego_truck.get_transform()

            location = transform.location
            rotation = transform.rotation

            control = ego_truck.get_control()

            observation = Observation(

                frame=frame,

                timestamp=timestamp,

                left_image=sensor_frame.left_rgb,

                center_image=sensor_frame.center_rgb,

                right_image=sensor_frame.right_rgb,

                steering=control.steer,

                throttle=control.throttle,

                brake=control.brake,

                speed=speed,

                x=location.x,

                y=location.y,

                z=location.z,

                roll=rotation.roll,

                pitch=rotation.pitch,

                yaw=rotation.yaw

            )

            recorder.record(observation)

            display_frames = {

                "left_rgb": sensor_frame.left_rgb,

                "center_rgb": sensor_frame.center_rgb,

                "right_rgb": sensor_frame.right_rgb

            }

            dashboard.update(
                display_frames,
                status={
                    "speed": speed,
                    "fps": fps,
                    "recording": recorder.recording,
                },
            )

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    finally:

        print("[INFO] Cleaning up...")

        recorder.stop()

        vehicles.disable_autopilot()

        sensors.destroy()

        vehicles.destroy_ego_truck()

        dashboard.close()

        simulator.disable_synchronous_mode()

        cv2.destroyAllWindows()

        print("[INFO] Shutdown complete.")


if __name__ == "__main__":
    main()