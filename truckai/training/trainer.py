from pathlib import Path

import torch
from tqdm import tqdm
from truckai.models.e2e_model import TruckAIModel

class Trainer:

    def __init__(
        self,
        model,
        train_loader,
        validation_loader,
        criterion,
        optimizer,
        device,
        checkpoint_dir="checkpoints",
    ):

        self.model = model.to(device)

        self.train_loader = train_loader
        self.validation_loader = validation_loader

        self.criterion = criterion
        self.optimizer = optimizer

        self.device = device
        self.scaler = torch.amp.GradScaler(
            "cuda",
            enabled=(self.device.type == "cuda")
        )

        self.checkpoint_dir = Path(checkpoint_dir)
        self.checkpoint_dir.mkdir(exist_ok=True)

        self.best_validation_loss = float("inf")
    
    def train_epoch(self):

        self.model.train()

        running_loss = 0.0

        progress = tqdm(
            self.train_loader,
            desc="Training",
            leave=False,
        )

        for batch in progress:

            left = batch["left"].to(self.device)
            center = batch["center"].to(self.device)
            right = batch["right"].to(self.device)

            speed = batch["speed"].float().to(self.device)

            targets = {

                "steering": batch["steering"].float().to(self.device),

                "throttle": batch["throttle"].float().to(self.device),

                "brake": batch["brake"].float().to(self.device),

            }

            with torch.amp.autocast(
                "cuda",
                enabled=(self.device.type == "cuda")
            ):

                predictions = self.model(
                    left,
                    center,
                    right,
                    speed,
                )

                losses = self.criterion(
                    predictions,
                    targets,
                )

            self.optimizer.zero_grad(set_to_none=True)

            self.scaler.scale(
                losses["total"]
            ).backward()

            self.scaler.step(
                self.optimizer
            )

            self.scaler.update()

            running_loss += losses["total"].item()

            progress.set_postfix(
                loss=f"{losses['total'].item():.4f}"
            )

        return running_loss / len(self.train_loader)
        
    @torch.no_grad()
    def validate_epoch(self):

        self.model.eval()

        running_loss = 0.0

        for batch in self.validation_loader:

            left = batch["left"].to(self.device)
            center = batch["center"].to(self.device)
            right = batch["right"].to(self.device)

            speed = batch["speed"].float().to(self.device)

            targets = {

                "steering": batch["steering"].float().to(self.device),

                "throttle": batch["throttle"].float().to(self.device),

                "brake": batch["brake"].float().to(self.device),

            }

            with torch.amp.autocast(
                "cuda",
                enabled=(self.device.type == "cuda")
            ):

                predictions = self.model(
                    left,
                    center,
                    right,
                    speed,
                )

                losses = self.criterion(
                    predictions,
                    targets,
                )

            running_loss += losses["total"].item()

        return running_loss / len(self.validation_loader)
    def save_checkpoint(
        self,
        epoch,
        validation_loss,
    ):

        if validation_loss >= self.best_validation_loss:
            return

        self.best_validation_loss = validation_loss

        checkpoint = {

            "epoch": epoch,

            "model": self.model.state_dict(),

            "optimizer": self.optimizer.state_dict(),

            "validation_loss": validation_loss,

        }

        torch.save(

            checkpoint,

            self.checkpoint_dir / "best_model.pth"

        )

        print("\n[INFO] Best model saved.")
    def train(self, epochs):

        for epoch in range(epochs):

            print()

            print("=" * 60)

            print(f"Epoch {epoch+1}/{epochs}")

            print("=" * 60)

            train_loss = self.train_epoch()

            validation_loss = self.validate_epoch()

            print()

            print(f"Train Loss      : {train_loss:.6f}")

            print(f"Validation Loss : {validation_loss:.6f}")

            self.save_checkpoint(
                epoch + 1,
                validation_loss,
            )