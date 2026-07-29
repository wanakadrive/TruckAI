import torch

from truckai.models.e2e_model import TruckAIModel
from truckai.training.dataloader import create_dataloaders
from truckai.training.losses import DrivingLoss
from truckai.training.trainer import Trainer


def main():

    device = torch.device(
        "cuda" if torch.cuda.is_available() else "cpu"
    )

    print(f"[INFO] Using device: {device}")

    train_loader, validation_loader = create_dataloaders(
        dataset_root="dataset",
        batch_size=16,
    )

    model = TruckAIModel()

    criterion = DrivingLoss()

    optimizer = torch.optim.Adam(
        model.parameters(),
        lr=1e-4,
    )

    trainer = Trainer(
        model=model,
        train_loader=train_loader,
        validation_loader=validation_loader,
        criterion=criterion,
        optimizer=optimizer,
        device=device,
    )

    trainer.train(
        epochs=10
    )


if __name__ == "__main__":
    main()