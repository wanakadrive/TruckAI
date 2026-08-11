import torch
import torch.nn as nn
import torchvision.models as models


class TruckAIModel(nn.Module):

    def __init__(self):

        super().__init__()

        backbone = models.mobilenet_v3_large(
            weights=models.MobileNet_V3_Large_Weights.DEFAULT
        )

        self.encoder = backbone.features

        self.pool = nn.AdaptiveAvgPool2d((1, 1))

        feature_size = 960
        
        self.sequence_feature_size = feature_size * 3 + 1

        self.gru = nn.GRU(

            input_size=self.sequence_feature_size,

            hidden_size=512,

            num_layers=2,

            dropout=0.2,

            batch_first=True

        )

        self.regressor = nn.Sequential(

            nn.Linear(512, 512),

            nn.ReLU(),

            nn.Dropout(0.3),

            nn.Linear(512, 256),

            nn.ReLU(),

            nn.Dropout(0.3),

            nn.Linear(256, 3)

        )

    def encode(self, image):

        features = self.encoder(image)

        features = self.pool(features)

        return torch.flatten(features, 1)

    def forward(
        self,
        left,
        center,
        right,
        speed
    ):

        batch_size = left.shape[0]

        sequence_length = left.shape[1]

        temporal_features = []

        for t in range(sequence_length):

            left_features = self.encode(
                left[:, t]
            )

            center_features = self.encode(
                center[:, t]
            )

            right_features = self.encode(
                right[:, t]
            )

            speed_features = speed[:, t].view(
                batch_size,
                1
            )

            fused = torch.cat(

                [

                    left_features,

                    center_features,

                    right_features,

                    speed_features

                ],

                dim=1

            )

            temporal_features.append(fused)

        temporal_features = torch.stack(

            temporal_features,

            dim=1

        )

        gru_output, hidden = self.gru(
            temporal_features
        )

        features = gru_output[:, -1]

        outputs = self.regressor(
            features
        )

        steering = torch.tanh(
            outputs[:, 0]
        )

        throttle = torch.sigmoid(
            outputs[:, 1]
        )

        brake = torch.sigmoid(
            outputs[:, 2]
        )

        return torch.stack(

            [

                steering,

                throttle,

                brake

            ],

            dim=1

        )