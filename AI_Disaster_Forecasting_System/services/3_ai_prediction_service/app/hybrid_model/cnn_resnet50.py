"""
CNN Module - ResNet-50 with Transfer Learning
Pre-trained on ImageNet, fine-tuned for disaster imagery
"""
import torch
import torch.nn as nn
from torchvision import models

def create_cnn_model(num_classes=4, pretrained=True):
    """
    Create ResNet-50 model for satellite imagery analysis
    
    Returns:
        PyTorch model with custom final layer
    """
    model = models.resnet50(pretrained=pretrained)
    
    # Freeze early layers
    for param in list(model.parameters())[:-20]:
        param.requires_grad = False
    
    # Replace final layer
    num_features = model.fc.in_features
    model.fc = nn.Sequential(
        nn.Dropout(0.5),
        nn.Linear(num_features, 512),
        nn.ReLU(),
        nn.Dropout(0.3),
        nn.Linear(512, 256)
    )
    
    return model

class CNNFeatureExtractor(nn.Module):
    """Extract features from satellite imagery"""
    
    def __init__(self):
        super().__init__()
        self.resnet = create_cnn_model()
    
    def forward(self, x):
        """Extract 256-dim feature vector"""
        return self.resnet(x)
