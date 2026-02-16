"""
LSTM Module for Time-Series Analysis
Processes seismic and meteorological sequences
"""
import torch
import torch.nn as nn

class LSTMModel(nn.Module):
    """LSTM for temporal sequence analysis"""
    
    def __init__(self, input_size=10, hidden_size=128, num_layers=2, output_size=256):
        super().__init__()
        
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        
        self.lstm = nn.LSTM(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            batch_first=True,
            dropout=0.3,
            bidirectional=True
        )
        
        self.fc = nn.Sequential(
            nn.Linear(hidden_size * 2, 512),  # *2 for bidirectional
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(512, output_size)
        )
    
    def forward(self, x):
        """
        Args:
            x: (batch, sequence_length, input_size)
        Returns:
            features: (batch, output_size)
        """
        # LSTM forward
        lstm_out, (hidden, cell) = self.lstm(x)
        
        # Take last hidden state from both directions
        last_hidden = torch.cat((hidden[-2], hidden[-1]), dim=1)
        
        # Fully connected layers
        features = self.fc(last_hidden)
        
        return features

def create_lstm_model():
    """Create LSTM model for time-series"""
    return LSTMModel(input_size=10, hidden_size=128, num_layers=2, output_size=256)
