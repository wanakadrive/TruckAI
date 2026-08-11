import time
import cv2
import carla

from truckai.simulator.client import CarlaClient
from truckai.simulator.vehicle import VehicleManager
from truckai.simulator.sensors import SensorManager
from truckai.ui.dashboard import Dashboard
from truckai.utils.spawn_manager import SpawnManager
from truckai.inference.predictor import Predictor


def configure_traffic_manager(traffic_manager):

    traffic_manager.set_global_distance_to_leading_vehicle(
        3.0
    )

    traffic_manager.global_percentage_speed_difference(
        10.0
    )

    print("[INFO] Traffic Manager configured.")


def choose_map():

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

                return maps[index]

        print("Invalid choice.")

def choose_weather(world):

    weather_options = {

        "1": (
            "Clear Noon",
            carla.WeatherParameters.ClearNoon
        ),

        "2": (
            "Cloudy Noon",
            carla.WeatherParameters.CloudyNoon
        ),

        "3": (
            "Wet Noon",
            carla.WeatherParameters.WetNoon
        ),

        "4": (
            "Wet Cloudy Noon",
            carla.WeatherParameters.WetCloudyNoon
        ),

        "5": (
            "Soft Rain Noon",
            carla.WeatherParameters.SoftRainNoon
        ),

        "6": (
            "Mid Rain Noon",
            carla.WeatherParameters.MidRainyNoon
        ),

        "7": (
            "Hard Rain Noon",
            carla.WeatherParameters.HardRainNoon
        ),

        "8": (
            "Clear Sunset",
            carla.WeatherParameters.ClearSunset
        ),

        "9": (
            "Cloudy Sunset",
            carla.WeatherParameters.CloudySunset
        ),

        "10": (
            "Wet Sunset",
            carla.WeatherParameters.WetSunset
        ),

        "11": (
            "Soft Rain Sunset",
            carla.WeatherParameters.SoftRainSunset
        ),

        "12": (
            "Hard Rain Sunset",
            carla.WeatherParameters.HardRainSunset
        ),

    }

    print("\n========== Weather ==========")

    for key, (name, _) in weather_options.items():

        print(f"{key}. {name}")

    while True:

        choice = input("\nChoice: ").strip()

        if choice in weather_options:

            name, weather = weather_options[choice]

            world.set_weather(weather)

            print(f"[INFO] Weather set to {name}")

            return

        print("Invalid choice.")


def main():

    print("=" * 50)
    print("         TruckAI Shadow Mode")
    print("=" * 50)

    simulator = CarlaClient()

    simulator.connect()

    selected_map = choose_map()

    simulator.load_map(selected_map)

    world = simulator.get_world()
    
    choose_weather(world)

    spawn_manager = SpawnManager(world)

    spawn_manager.choose_region()

    traffic_manager = simulator.get_traffic_manager()

    configure_traffic_manager(
        traffic_manager
    )

    predictor = Predictor(
        checkpoint_path="checkpoints/V_06.pth"
    )

    vehicles = VehicleManager(
        world,
        traffic_manager,
        spawn_manager
    )

    dashboard = Dashboard()

    sensors = None

    ego_truck = None

    try:

        print("[INFO] Spawning ego truck...")

        ego_truck = vehicles.spawn_ego_truck()

        print("[INFO] Manual AI control enabled.")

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

            if sensor_frame is not None:

                break

        print("[INFO] Cameras synchronized.")

        previous_time = time.time()
        
        while True:

            simulator.tick()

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

            steering, throttle, brake = predictor.predict(

                sensor_frame.left_rgb,

                sensor_frame.center_rgb,

                sensor_frame.right_rgb,

                speed

            )
            
            steering = float(max(-1.0, min(1.0, steering)))
            throttle = float(max(0.0, min(1.0, throttle)))
            brake = float(max(0.0, min(1.0, brake)))

            if throttle > brake:
                brake = 0.0
            else:
                throttle = 0.0        
                
            control = carla.VehicleControl()

            control.steer = steering
            control.throttle = throttle
            control.brake = brake

            control.hand_brake = False
            control.reverse = False
            control.manual_gear_shift = False

            ego_truck.apply_control(control)    
            
            now = time.time()

            fps = 1 / max(
                now - previous_time,
                1e-5
            )

            previous_time = now

            dashboard.update(

                {

                    "left_rgb": sensor_frame.left_rgb,

                    "center_rgb": sensor_frame.center_rgb,

                    "right_rgb": sensor_frame.right_rgb,

                },

                status={

                    "speed": speed,
                    "fps": fps,
                    "recording": False,

                   "steering": steering,
                    "throttle": throttle,
                    "brake": brake

               }

            )

            print(

                f"\r"

                f"Speed {speed:6.1f} km/h | "

                f"Steer {steering:+.3f} | "

                f"Throttle {throttle:.3f} | "

                f"Brake {brake:.3f}",

                end=""

            )

            if cv2.waitKey(1) & 0xFF == ord("q"):

                print()

                break

    finally:

        print("\n[INFO] Cleaning up...")

        try:

            if sensors is not None:
                sensors.destroy()

        except Exception as e:

            print(e)

        try:

            vehicles.disable_autopilot()

        except Exception as e:

            print(e)

        try:

            vehicles.destroy_ego_truck()

        except Exception as e:

            print(e)

        try:

            dashboard.close()

        except Exception as e:

            print(e)

        simulator.disable_synchronous_mode()

        cv2.destroyAllWindows()

        print("[INFO] Shutdown complete.")


if __name__ == "__main__":

    main()