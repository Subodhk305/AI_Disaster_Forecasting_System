"""Dataset Loader"""
import torch
from torch.utils.data import Dataset, DataLoader
import numpy as np

class DisasterDataset(Dataset):
    def __init__(self, data_path):
        self.data_path = data_path
        # Load preprocessed data
        # In production: load actual satellite imagery and time-series
        self.satellite_images = np.random.randn(1000, 3, 224, 224)
        self.time_series = np.random.randn(1000, 30, 10)
        self.labels = np.random.randint(0, 4, 1000)
    
    def __len__(self):
        return len(self.labels)
    
    def __getitem__(self, idx):
        return (
            torch.tensor(self.satellite_images[idx], dtype=torch.float32),
            torch.tensor(self.time_series[idx], dtype=torch.float32),
            torch.tensor(self.labels[idx], dtype=torch.long)
        )
    
    def get_dataloaders(self, batch_size=32):
        train_size = int(0.7 * len(self))
        val_size = int(0.15 * len(self))
        test_size = len(self) - train_size - val_size
        
        train_set, val_set, test_set = torch.utils.data.random_split(
            self, [train_size, val_size, test_size]
        )
        
        train_loader = DataLoader(train_set, batch_size=batch_size, shuffle=True)
        val_loader = DataLoader(val_set, batch_size=batch_size)
        test_loader = DataLoader(test_set, batch_size=batch_size)
        
        return train_loader, val_loader, test_loader