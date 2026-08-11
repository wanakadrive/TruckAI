import json

from truckai.navigation.position import Position
from truckai.navigation.waypoint import Waypoint
from truckai.navigation.commands import NavigationCommand


class RouteLoader:

    def __init__(self, filename):

        self.filename = filename

    def load(self):

        with open(self.filename, "r") as f:

            raw = json.load(f)

        route = []

        for point in raw:

            position = Position(

                x=point["position"][0],

                y=point["position"][1],

                z=point["position"][2]

            )

            waypoint = Waypoint(

                position=position,

                radius=float(point["radius"]),

                command=NavigationCommand(
                    point["command"]
                )

            )

            route.append(waypoint)

        return route