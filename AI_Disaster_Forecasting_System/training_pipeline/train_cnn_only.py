"""Train CNN (ResNet-50) only"""
import torch
import torch.nn as nn
import torch.optim as optim
from torchvision import models

def train_cnn(train_loader, val_loader, epochs=50):
    """Train ResNet-50 for satellite imagery"""
    model = models.resnet50(pretrained=True)
    
    # Freeze layers
    for param in list(model.parameters())[:-20]:
        param.requires_grad = False
    
    # Custom head
    model.fc = nn.Sequential(
        nn.Dropout(0.5),
        nn.Linear(model.fc.in_features, 512),
        nn.ReLU(),
        nn.Dropout(0.3),
        nn.Linear(512, 256)
    )
    
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=0.001)
    
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    model.to(device)
    
    for epoch in range(epochs):
        model.train()
        total_loss = 0
        
        for batch in train_loader:
            imgs, _, labels = batch
            imgs, labels = imgs.to(device), labels.to(device)
            
            optimizer.zero_grad()
            outputs = model(imgs)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer.step()
            
            total_loss += loss.item()
        
        print(f"Epoch {epoch+1}/{epochs}, Loss: {total_loss/len(train_loader):.4f}")
    
    return model