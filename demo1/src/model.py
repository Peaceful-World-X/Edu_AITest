import torch
import torch.nn as nn
import torch.nn.functional as F

class DefectPredictionModel(nn.Module):
    """
    用于软件缺陷预测的神经网络模型
    """
    def __init__(self, input_size):
        super(DefectPredictionModel, self).__init__()
        self.fc1 = nn.Linear(input_size, 64)
        self.dropout1 = nn.Dropout(0.3)
        self.fc2 = nn.Linear(64, 32)
        self.dropout2 = nn.Dropout(0.3)
        self.fc3 = nn.Linear(32, 16)
        self.fc4 = nn.Linear(16, 1)

    def forward(self, x):
        x = F.relu(self.fc1(x))
        x = self.dropout1(x)
        x = F.relu(self.fc2(x))
        x = self.dropout2(x)
        x = F.relu(self.fc3(x))
        x = torch.sigmoid(self.fc4(x))
        return x

class SimpleDefectModel(nn.Module):
    """
    简单的神经网络模型
    """
    def __init__(self, input_size):
        super(SimpleDefectModel, self).__init__()
        self.fc1 = nn.Linear(input_size, 64)
        self.fc2 = nn.Linear(64, 32)
        self.fc3 = nn.Linear(32, 1)

    def forward(self, x):
        x = F.relu(self.fc1(x))
        x = F.relu(self.fc2(x))
        x = torch.sigmoid(self.fc3(x))
        return x

def create_model(input_shape):
    """
    创建神经网络模型用于软件缺陷预测

    Args:
        input_shape: 输入特征的维度

    Returns:
        model: PyTorch模型
    """
    model = DefectPredictionModel(input_shape)
    return model

def create_simple_model(input_shape):
    """
    创建简单的神经网络模型

    Args:
        input_shape: 输入特征的维度

    Returns:
        model: 简单的PyTorch模型
    """
    model = SimpleDefectModel(input_shape)
    return model
