from torch.utils.data import DataLoader
from torch.utils.data import random_split

from truckai.training.dataset import TruckDataset
from truckai.transforms.transforms import (
    get_training_transform,
    get_validation_transform
)


def create_dataloaders(
    dataset_root="dataset",
    batch_size=16,
    validation_split=0.2,
    shuffle=True,
    num_workers=4,
):
    """
    Creates train and validation DataLoaders.
    """

    full_dataset = TruckDataset(
        dataset_root=dataset_root,
        transform=get_training_transform()
    )

    validation_size = int(
        len(full_dataset) * validation_split
    )

    training_size = (
        len(full_dataset) - validation_size
    )

    train_dataset, validation_dataset = random_split(
        full_dataset,
        [training_size, validation_size]
    )

    # Validation should never use augmentations.
    validation_dataset.dataset.transform = (
        get_validation_transform()
    )

    train_loader = DataLoader(
        train_dataset,
        batch_size=batch_size,
        shuffle=shuffle,
        num_workers=8,
        pin_memory=True,
        persistent_workers=True,
        prefetch_factor=4,
    )

    validation_loader = DataLoader(
        validation_dataset,
        batch_size=batch_size,
        shuffle=False,
        num_workers=8,
        pin_memory=True,
        persistent_workers=True,
        prefetch_factor=4,
    )

    return train_loader, validation_loader