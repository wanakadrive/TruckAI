import torch
from torchvision import transforms


class ImagePreprocessor:

    def __init__(self, device):

        self.device = device

        self.transform = transforms.Compose([

            transforms.ToPILImage(),

            transforms.Resize((224, 224)),

            transforms.ToTensor(),

            transforms.Normalize(

                mean=[0.485, 0.456, 0.406],

                std=[0.229, 0.224, 0.225]

            )

        ])

    def __call__(self, image):

        image = self.transform(image)

        image = image.unsqueeze(0)

        return image.to(self.device)