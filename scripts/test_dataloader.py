from truckai.training.dataloader import (
    create_dataloaders
)

train_loader, validation_loader = (
    create_dataloaders(
        dataset_root="dataset",
        batch_size=8
    )
)

print()

print("Training batches:", len(train_loader))

print("Validation batches:", len(validation_loader))

print()

batch = next(iter(train_loader))

print(batch.keys())

print()

print("Left:", batch["left"].shape)

print("Center:", batch["center"].shape)

print("Right:", batch["right"].shape)

print("Steering:", batch["steering"].shape)

print("Throttle:", batch["throttle"].shape)

print("Brake:", batch["brake"].shape)