import torch

from truckai.training.losses import DrivingLoss

criterion = DrivingLoss()

predictions = {

    "steering": torch.randn(8),

    "throttle": torch.rand(8),

    "brake": torch.rand(8),

}

targets = {

    "steering": torch.randn(8),

    "throttle": torch.rand(8),

    "brake": torch.rand(8),

}

loss = criterion(
    predictions,
    targets
)

print(loss)