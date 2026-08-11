import math

from truckai.navigation.commands import NavigationCommand


class MissionManager:

    def __init__(self, route):

        self.route = route

        self.current_index = 0

    def reset(self):

        self.current_index = 0

    def finished(self):

        return self.current_index >= len(self.route)

    def progress(self):

        if len(self.route) == 0:

            return 1.0

        return self.current_index / len(self.route)

    def current_waypoint(self):

        if self.finished():

            return None

        return self.route[self.current_index]

    def current_command(self):

        if self.finished():

            return NavigationCommand.FOLLOW

        return self.route[self.current_index].command

    def update(self, position):

        if self.finished():

            return NavigationCommand.FOLLOW

        waypoint = self.route[self.current_index]

        dx = position.x - waypoint.position.x
        dy = position.y - waypoint.position.y
        dz = position.z - waypoint.position.z

        distance = math.sqrt(

            dx * dx +

            dy * dy +

            dz * dz

        )

        if distance <= waypoint.radius:

            command = waypoint.command

            self.current_index += 1

            return command

        return NavigationCommand.FOLLOW