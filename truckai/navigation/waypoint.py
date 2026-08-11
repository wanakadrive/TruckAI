from dataclasses import dataclass

from truckai.navigation.commands import NavigationCommand
from truckai.navigation.position import Position


@dataclass(frozen=True)
class Waypoint:

    position: Position

    radius: float

    command: NavigationCommand