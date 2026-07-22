import carla
import numpy as np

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
        self.frames = {}
        
    def _rgb_callback(self, name, image):
        """
        Store the latest frame from a named camera.
        """

        array = np.frombuffer(image.raw_data, dtype=np.uint8)
        array = array.reshape((image.height, image.width, 4))

        # BGRA -> BGR
        array = array[:, :, :3]

        self.frames[name] = array

    def spawn_rgb_camera(self, config):

        blueprint = self.blueprint_library.find(self.RGB_BLUEPRINT)

        blueprint.set_attribute("image_size_x", "1280")
        blueprint.set_attribute("image_size_y", "720")
        blueprint.set_attribute("fov", "90")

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

        
    def get_latest_frames(self):
        return self.frames
        

    def destroy(self):

        for sensor in self.sensors.values():
            sensor.destroy()

        self.sensors.clear()
        self.frames.clear()

        print("[INFO] All sensors destroyed.")