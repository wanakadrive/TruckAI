import carla
import numpy as np


class SensorManager:
    """
    Handles all sensors attached to the ego truck.
    """

    RGB_BLUEPRINT = "sensor.camera.rgb"

    def __init__(self, world, ego_truck):

        self.world = world
        self.ego_truck = ego_truck

        self.blueprint_library = world.get_blueprint_library()

        self.rgb_camera = None
        self.latest_rgb_frame = None
        
    def _rgb_callback(self, image):
        """
        Store the latest RGB frame as a NumPy array.
        """

        array = np.frombuffer(image.raw_data, dtype=np.uint8)
        array = array.reshape((image.height, image.width, 4))
        array = array[:, :, :3]

        self.latest_rgb_frame = array

    def spawn_center_camera(self):

        blueprint = self.blueprint_library.find(self.RGB_BLUEPRINT)

        blueprint.set_attribute("image_size_x", "1280")
        blueprint.set_attribute("image_size_y", "720")
        blueprint.set_attribute("fov", "90")

        transform = carla.Transform(
            carla.Location(
                x=3.2,
                y=0.0,
                z=3.5
            ),
            carla.Rotation(
                pitch=-5.0
            )
        )

        self.rgb_camera = self.world.spawn_actor(
            blueprint,
            transform,
            attach_to=self.ego_truck
        )

        self.rgb_camera.listen(self._rgb_callback)

        print("[INFO] Center RGB camera attached.")

        return self.rgb_camera

        
    def get_latest_rgb_frame(self):
        return self.latest_rgb_frame
        

    def destroy(self):

        if self.rgb_camera is not None:

            self.rgb_camera.destroy()

            self.rgb_camera = None

            print("[INFO] Camera destroyed.")