import cv2
import time

import carla

from truckai.utils.spawn_manager import SpawnManager
from truckai.simulator.client import CarlaClient
from truckai.simulator.vehicle import VehicleManager
from truckai.simulator.sensors import SensorManager
from truckai.data.recorder import DatasetRecorder
from truckai.data.observation import Observation
from truckai.ui.dashboard import Dashboard


WEATHERS = {

    "1": ("Clear Noon", carla.WeatherParameters.ClearNoon),
    "2": ("Cloudy Noon", carla.WeatherParameters.CloudyNoon),
    "3": ("Wet Noon", carla.WeatherParameters.WetNoon),
    "4": ("Soft Rain Noon", carla.WeatherParameters.SoftRainNoon),
    "5": ("Hard Rain Noon", carla.WeatherParameters.HardRainNoon),
    "6": ("Clear Sunset", carla.WeatherParameters.ClearSunset),
    "7": ("Hard Rain Sunset", carla.WeatherParameters.HardRainSunset),

}


def choose_weather():

    print("\n========== Weather ==========")

    for key, value in WEATHERS.items():
        print(f"{key}. {value[0]}")

    while True:

        choice = input("\nChoice: ")

        if choice in WEATHERS:
            return WEATHERS[choice]

        print("Invalid choice.")



def get_integer(prompt, default):

    value = input(f"{prompt} [{default}]: ")

    if value.strip() == "":
        return default

    try:
        return int(value)

    except ValueError:
        return default



def configure_traffic_manager(traffic_manager):

    traffic_manager.set_global_distance_to_leading_vehicle(
        3.0
    )

    traffic_manager.global_percentage_speed_difference(
        10.0
    )

    print("[INFO] Traffic Manager configured.")



def main():

    print("=" * 50)
    print("        TruckAI Dataset Collector")
    print("=" * 50)

    simulator = CarlaClient()
    simulator.connect()

    # -----------------------------
    # Select map
    # -----------------------------

    maps = [
        "Town01",
        "Town02",
        "Town03",
        "Town04",
        "Town05",
        "Town06",
        "Town07",
        "Town10HD",
    ]

    print("\n========== Maps ==========")

    for i, map_name in enumerate(maps, start=1):
        print(f"{i}. {map_name}")

    while True:

        choice = input("\nChoice: ").strip()

        if choice.isdigit():

            index = int(choice) - 1

            if 0 <= index < len(maps):

                selected_map = maps[index]

                break

        print("Invalid choice.")

    # -----------------------------
    # Load selected map
    # -----------------------------

    simulator.load_map(selected_map)

    world = simulator.get_world()

    # -----------------------------
    # Choose spawn region
    # -----------------------------

    spawn_manager = SpawnManager(world)

    spawn_manager.choose_region()

    traffic_manager = simulator.get_traffic_manager()

    configure_traffic_manager(
        traffic_manager
    )

    # -----------------------------
    # Weather
    # -----------------------------

    weather_name, weather = choose_weather()

    world.set_weather(weather)

    print(
        f"[INFO] Weather set: {weather_name}"
    )

    # -----------------------------
    # Traffic
    # -----------------------------

    npc_count = get_integer(
        "NPC Vehicles",
        50
    )

    pedestrians = get_integer(
        "Pedestrians",
        0
    )

    print("\n========== Configuration ==========")

    print(f"Map          : {selected_map}")
    print(f"Weather      : {weather_name}")
    print(f"NPC Vehicles : {npc_count}")
    print(f"Pedestrians  : {pedestrians}")

    print("===================================\n")

    input(
        "Press ENTER to start recording setup..."
    )

    vehicles = VehicleManager(
        world,
        traffic_manager,
        spawn_manager
    )

    try:

        print("[INFO] Spawning NPC traffic...")

        traffic_seed = int(time.time())

        vehicles.spawn_npc_vehicles(
            npc_count,
            seed=traffic_seed
        )

        print("[INFO] Spawning ego truck...")

        ego_truck = vehicles.spawn_ego_truck()


        vehicles.enable_autopilot(
            traffic_manager
        )


        speed_limit = ego_truck.get_speed_limit()

        if speed_limit <= 50:
            target_speed = 35.0
        else:
            target_speed = 55.0

        percentage = 100 * (1 - target_speed / speed_limit)

        traffic_manager.vehicle_percentage_speed_difference(
            ego_truck,
           percentage
        )

        print(
          f"[INFO] Speed limited to approximately {target_speed:.0f} km/h"
        )


        sensors = SensorManager(
            world,
            ego_truck
        )


        sensors.spawn_all_rgb_cameras()


        print("[INFO] Waiting for camera synchronization...")


        while True:

            simulator.tick()

            sensor_frame = (
                sensors.get_synchronized_frames()
            )

            if sensor_frame:
                break


        print("[INFO] Cameras synchronized.")


        dashboard = Dashboard()


        recorder = DatasetRecorder()


        recorder.start_episode(
            metadata={

                "map":
                    simulator.get_map_name(),

                "weather":
                    weather_name,

                "npc_vehicle_count":
                    npc_count,

                "pedestrian_count":
                    pedestrians,

                 "traffic_seed":
                    traffic_seed
            }
        )


        print("\n[INFO] Recording started.")
        print("[INFO] Press Q to stop.\n")


        previous_time = time.time()


        while True:


            simulator.tick()


            snapshot = (
                simulator.get_snapshot()
            )


            frame = snapshot.frame

            timestamp = (
                snapshot.timestamp.elapsed_seconds
            )


            sensor_frame = (
                sensors.get_synchronized_frames()
            )


            if sensor_frame is None:
                continue



            velocity = ego_truck.get_velocity()


            speed = (
                velocity.x ** 2 +
                velocity.y ** 2 +
                velocity.z ** 2
            ) ** 0.5 * 3.6



            transform = (
                ego_truck.get_transform()
            )

            location = transform.location
            rotation = transform.rotation


            control = (
                ego_truck.get_control()
            )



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


            recorder.record(
                observation
            )


            now = time.time()

            fps = (
                1 /
                max(now - previous_time, 0.0001)
            )

            previous_time = now



            dashboard.update(

                {

                    "left_rgb":
                        sensor_frame.left_rgb,

                    "center_rgb":
                        sensor_frame.center_rgb,

                    "right_rgb":
                        sensor_frame.right_rgb

                },

                status={

                    "speed":
                        speed,

                    "fps":
                        fps,

                    "recording":
                        True

                }

            )


            if cv2.waitKey(1) & 0xFF == ord("q"):
                break



    finally:

        print(
            "\n[INFO] Cleaning up..."
        )

        try:
            recorder.stop()
        except:
            pass


        try:
            sensors.destroy()
        except:
            pass


        try:
            vehicles.disable_autopilot()
        except:
            pass


        try:
            vehicles.destroy_npc_vehicles()
        except:
            pass


        try:
            vehicles.destroy_ego_truck()
        except:
            pass


        try:
            dashboard.close()
        except:
            pass


        simulator.disable_synchronous_mode()


        cv2.destroyAllWindows()


        print(
            "[INFO] Shutdown complete."
        )



if __name__ == "__main__":
    main()