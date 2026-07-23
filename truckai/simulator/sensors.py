import carla
import numpy as np
import queue
from truckai.simulator.sensor_frame import SensorFrame

#Camera configuration
CENTER_CAMERA = {
    "name": "center_rgb",
    "x": 3.2,
    "y": 0.0,
    "z": 3.5,
    "pitch": -5.0,
    "yaw": 0.0
}

LEFT_CAMERA = {
    "name": "left_rgb",
    "x": 3.2,
    "y": -0.45,
    "z": 3.5,
    "pitch": -5.0,
    "yaw": 0.0
}

RIGHT_CAMERA = {
    "name": "right_rgb",
    "x": 3.2,
    "y": 0.45,
    "z": 3.5,
    "pitch": -5.0,
    "yaw": 0.0
}

class SensorManager:
    """
    Handles all sensors attached to the ego truck.
    """

    RGB_BLUEPRINT = "sensor.camera.rgb"

    def __init__(self, world, ego_truck):

        self.world = world
        self.ego_truck = ego_truck

        self.blueprint_library = world.get_blueprint_library()

        self.sensors = {}
        self.queues = {}
        self.frames = {}
        
    def _rgb_callback(self, name, image):
        """
        Store the latest frame from a named camera.
        """

        array = np.frombuffer(image.raw_data, dtype=np.uint8)
        array = array.reshape((image.height, image.width, 4))

        # BGRA -> BGR
        array = array[:, :, :3]

        self.queues[name].put({

            "frame": image.frame,

            "timestamp": image.timestamp,

            "image": array

        })
        
    def spawn_rgb_camera(self, config):

        blueprint = self.blueprint_library.find(self.RGB_BLUEPRINT)

        blueprint.set_attribute("image_size_x", "960")
        blueprint.set_attribute("image_size_y", "540")
        blueprint.set_attribute("fov", "90")
        blueprint.set_attribute("sensor_tick", "0.05")

        transform = carla.Transform(
            carla.Location(
                x=config["x"],
                y=config["y"],
                z=config["z"]
            ),
            carla.Rotation(
                pitch=config["pitch"],
                yaw=config["yaw"]
            )
        )
        self.queues[config["name"]] = queue.Queue()
        camera = self.world.spawn_actor(
            blueprint,
            transform,
            attach_to=self.ego_truck
        )

        self.sensors[config["name"]] = camera

        camera.listen(
            lambda image: self._rgb_callback(config["name"], image)
        )

        print(f"[INFO] {config['name']} attached.")

        return camera
        
    def spawn_all_rgb_cameras(self):

        self.spawn_rgb_camera(CENTER_CAMERA)
        self.spawn_rgb_camera(LEFT_CAMERA)
        self.spawn_rgb_camera(RIGHT_CAMERA)

        print("[INFO] All RGB cameras attached.")

        
    def get_synchronized_frames(self):
        """
        Returns one synchronized frame from all cameras.
        """

        while True:

            frames = {}

            # Read one frame from every queue
            for name, q in self.queues.items():

                try:
                    frames[name] = q.get(timeout=1.0)

                except queue.Empty:
                    return None

            frame_numbers = [data["frame"] for data in frames.values()]

            # Already synchronized
            if len(set(frame_numbers)) == 1:

                return SensorFrame(

                    frame=frame_numbers[0],

                    timestamp=frames["center_rgb"]["timestamp"],

                    left_rgb=frames["left_rgb"]["image"],

                    center_rgb=frames["center_rgb"]["image"],

                    right_rgb=frames["right_rgb"]["image"]

                )

            newest_frame = max(frame_numbers)

            print(
                f"[WARNING] Camera desync. "
                f"Resyncing to frame {newest_frame}..."
            )

            # Catch older cameras up
            for name in frames:

                while frames[name]["frame"] < newest_frame:

                    try:
                        frames[name] = self.queues[name].get(timeout=1.0)

                    except queue.Empty:
                        return None

            # Verify again
            if len({f["frame"] for f in frames.values()}) == 1:

                return SensorFrame(

                    frame=newest_frame,

                    timestamp=frames["center_rgb"]["timestamp"],

                    left_rgb=frames["left_rgb"]["image"],

                    center_rgb=frames["center_rgb"]["image"],

                    right_rgb=frames["right_rgb"]["image"]

                )
        

    def destroy(self):

        for sensor in self.sensors.values():
            sensor.destroy()

        self.sensors.clear()
        self.frames.clear()
        self.queues.clear()

        print("[INFO] All sensors destroyed.")