import torch.nn as nn


class DrivingLoss(nn.Module):

    def __init__(
        self,
        steering_weight=2.0,
        throttle_weight=1.0,
        brake_weight=1.0,
    ):

        super().__init__()

        self.mse = nn.MSELoss()

        self.steering_weight = steering_weight
        self.throttle_weight = throttle_weight
        self.brake_weight = brake_weight

    def forward(self, predictions, targets):

        steering_loss = self.mse(
            predictions["steering"],
            targets["steering"]
        )

        throttle_loss = self.mse(
            predictions["throttle"],
            targets["throttle"]
        )

        brake_loss = self.mse(
            predictions["brake"],
            targets["brake"]
        )

        total_loss = (

            self.steering_weight * steering_loss +

            self.throttle_weight * throttle_loss +

            self.brake_weight * brake_loss

        )

        return {

            "total": total_loss,

            "steering": steering_loss,

            "throttle": throttle_loss,

            "brake": brake_loss

        }