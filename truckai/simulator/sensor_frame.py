from dataclasses import dataclass
import numpy as np


@dataclass(slots=True)
class SensorFrame:
    """
    Represents one synchronized capture from every sensor
    for a single CARLA simulation frame.
    """

    frame: int
    timestamp: float

    left_rgb: np.ndarray
    center_rgb: np.ndarray
    right_rgb: np.ndarray