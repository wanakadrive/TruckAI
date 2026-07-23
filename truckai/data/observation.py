from dataclasses import dataclass
import numpy as np


@dataclass(slots=True)
class Observation:
    """
    Represents one complete snapshot of the autonomous truck.

    Every Observation corresponds to exactly one moment in time.
    """

    # ---------- Frame Information ----------
    frame: int
    timestamp: float

    # ---------- Camera Images ----------
    left_image: np.ndarray
    center_image: np.ndarray
    right_image: np.ndarray

    # ---------- Vehicle Control ----------
    steering: float
    throttle: float
    brake: float

    # ---------- Vehicle State ----------
    speed: float

    # ---------- Position ----------
    x: float
    y: float
    z: float

    # ---------- Orientation ----------
    roll: float
    pitch: float
    yaw: float