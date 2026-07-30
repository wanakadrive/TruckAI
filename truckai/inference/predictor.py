import torch

from truckai.models.e2e_model import TruckAIModel
from truckai.inference.preprocess import ImagePreprocessor


class Predictor:

    def __init__(
        self,
        checkpoint_path,
        device=None
    ):

        if device is None:

            device = (
                "cuda"
                if torch.cuda.is_available()
                else "cpu"
            )

        self.device = torch.device(device)

        print(f"[INFO] Using device: {self.device}")

        self.model = TruckAIModel()

        checkpoint = torch.load(
            checkpoint_path,
            map_location=self.device
        )

        self.model.load_state_dict(checkpoint["model"])

        self.model.to(self.device)

        self.model.eval()

        self.preprocess = ImagePreprocessor(
            self.device
        )

        print("[INFO] Model loaded.")

    @torch.no_grad()
    def predict(
        self,
        left,
        center,
        right,
        speed
    ):

        left = self.preprocess(left)

        center = self.preprocess(center)

        right = self.preprocess(right)

        speed = torch.tensor(
            [speed],
            dtype=torch.float32,
            device=self.device
        )

        outputs = self.model(

            left,

            center,

            right,

            speed

        )

        steering = outputs[0, 0].item()

        throttle = outputs[0, 1].item()

        brake = outputs[0, 2].item()

        steering = max(-1.0, min(1.0, steering))

        throttle = max(0.0, min(1.0, throttle))

        brake = max(0.0, min(1.0, brake))

        return steering, throttle, brake