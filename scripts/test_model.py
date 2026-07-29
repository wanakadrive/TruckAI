import torch

from truckai.models.e2e_model import TruckAIModel

model = TruckAIModel()

left = torch.randn(8, 3, 224, 224)
center = torch.randn(8, 3, 224, 224)
right = torch.randn(8, 3, 224, 224)

# Normalized speed values (0.0–1.0)
speed = torch.rand(8)

outputs = model(
    left,
    center,
    right,
    speed
)

print()

print(outputs["steering"].shape)
print(outputs["throttle"].shape)
print(outputs["brake"].shape)