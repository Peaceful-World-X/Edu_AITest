import torch
import torch.nn as nn
import torch.nn.functional as F

class DefectPredictionModel(nn.Module):
    """
    改进的软件缺陷预测神经网络模型
    - 添加批归一化层提高训练稳定性
    - 使用LeakyReLU激活函数避免死神经元
    - 调整网络深度和宽度
    - 优化Dropout策略
    """
    def __init__(self, input_size, dropout_rate=0.2):
        super(DefectPredictionModel, self).__init__()

        # 第一层：输入层到隐藏层1
        self.fc1 = nn.Linear(input_size, 128)
        self.bn1 = nn.BatchNorm1d(128)
        self.dropout1 = nn.Dropout(dropout_rate)

        # 第二层：隐藏层1到隐藏层2
        self.fc2 = nn.Linear(128, 64)
        self.bn2 = nn.BatchNorm1d(64)
        self.dropout2 = nn.Dropout(dropout_rate)

        # 第三层：隐藏层2到隐藏层3
        self.fc3 = nn.Linear(64, 32)
        self.bn3 = nn.BatchNorm1d(32)
        self.dropout3 = nn.Dropout(dropout_rate * 0.5)  # 减少最后层的dropout

        # 第四层：隐藏层3到隐藏层4
        self.fc4 = nn.Linear(32, 16)
        self.bn4 = nn.BatchNorm1d(16)

        # 输出层
        self.fc5 = nn.Linear(16, 1)

        # 初始化权重
        self._initialize_weights()

    def _initialize_weights(self):
        """使用Xavier初始化权重"""
        for m in self.modules():
            if isinstance(m, nn.Linear):
                nn.init.xavier_uniform_(m.weight)
                if m.bias is not None:
                    nn.init.constant_(m.bias, 0)

    def forward(self, x):
        # 第一层
        x = self.fc1(x)
        x = self.bn1(x)
        x = F.leaky_relu(x, negative_slope=0.01)
        x = self.dropout1(x)

        # 第二层
        x = self.fc2(x)
        x = self.bn2(x)
        x = F.leaky_relu(x, negative_slope=0.01)
        x = self.dropout2(x)

        # 第三层
        x = self.fc3(x)
        x = self.bn3(x)
        x = F.leaky_relu(x, negative_slope=0.01)
        x = self.dropout3(x)

        # 第四层
        x = self.fc4(x)
        x = self.bn4(x)
        x = F.leaky_relu(x, negative_slope=0.01)

        # 输出层
        x = torch.sigmoid(self.fc5(x))
        return x

class SimpleDefectModel(nn.Module):
    """
    改进的轻量级神经网络模型
    适用于小数据集或快速原型
    """
    def __init__(self, input_size, dropout_rate=0.15):
        super(SimpleDefectModel, self).__init__()
        self.fc1 = nn.Linear(input_size, 64)
        self.bn1 = nn.BatchNorm1d(64)
        self.dropout1 = nn.Dropout(dropout_rate)

        self.fc2 = nn.Linear(64, 32)
        self.bn2 = nn.BatchNorm1d(32)
        self.dropout2 = nn.Dropout(dropout_rate)

        self.fc3 = nn.Linear(32, 1)

        # 初始化权重
        self._initialize_weights()

    def _initialize_weights(self):
        """使用Xavier初始化权重"""
        for m in self.modules():
            if isinstance(m, nn.Linear):
                nn.init.xavier_uniform_(m.weight)
                if m.bias is not None:
                    nn.init.constant_(m.bias, 0)

    def forward(self, x):
        x = self.fc1(x)
        x = self.bn1(x)
        x = F.leaky_relu(x, negative_slope=0.01)
        x = self.dropout1(x)

        x = self.fc2(x)
        x = self.bn2(x)
        x = F.leaky_relu(x, negative_slope=0.01)
        x = self.dropout2(x)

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
