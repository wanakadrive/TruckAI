from truckai.training.dataset import TruckDataset
from truckai.transforms.transforms import (
    get_training_transform,
)

dataset = TruckDataset(
    "dataset",
    transform=get_training_transform()
)

print()

print("Dataset size:", len(dataset))

sample = dataset[0]

print()

print(sample.keys())

print()

print("Frame:", sample["frame"])

print("Steering:", sample["steering"])

print("Throttle:", sample["throttle"])

print("Brake:", sample["brake"])

print()

print(sample["left"].size)

print(sample["center"].size)

print(sample["right"].size)

print(type(sample["left"]))

print(sample["left"].shape)