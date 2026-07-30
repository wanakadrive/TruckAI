import carla
import time


def main():

    client = carla.Client("localhost", 2000)
    client.set_timeout(10.0)

    world = client.get_world()

    spawn_points = world.get_map().get_spawn_points()

    print(f"\nMap: {world.get_map().name}")
    print(f"Spawn points: {len(spawn_points)}")

    debug = world.debug

    for index, transform in enumerate(spawn_points):

        location = transform.location

        debug.draw_string(
            location,
            str(index),
            draw_shadow=False,
            color=carla.Color(255, 0, 0),
            life_time=300.0,
            persistent_lines=True
        )

    print("\nSpawn point numbers are now visible in CARLA.")
    print("Drive around and note the ones you like.")
    print("Press Ctrl+C when finished.")

    try:
        while True:
            time.sleep(1)

    except KeyboardInterrupt:
        print("\nDone.")


if __name__ == "__main__":
    main()