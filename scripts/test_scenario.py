from truckai.simulator.client import CarlaClient
from truckai.experiment.scenario import ScenarioManager


simulator = CarlaClient()
simulator.connect()

scenario = ScenarioManager(simulator)

print()

print("Available maps:")

for m in scenario.get_available_maps():

    print(m)

print()

scenario.set_weather("Hard Rain Sunset")
for _ in range(10):
    simulator.tick()