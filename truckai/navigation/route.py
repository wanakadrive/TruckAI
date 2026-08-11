from dataclasses import dataclass


@dataclass
class RoutePoint:

    position: tuple[float, float, float]

    radius: float

    command: str