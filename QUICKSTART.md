# 🚀 AITest 快速开始指南

## 🎯 5分钟快速体验

### 1. 环境检查
```bash
# 检查Python版本 (需要3.10+)
python --version

# 检查pip版本
pip --version
```

### 2. 安装依赖
```bash
# 使用清华源安装 (推荐)
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 或使用默认源
pip install -r requirements.txt
```

### 3. 立即体验 - 推荐演示顺序

#### 🔬 第一步：机器学习基础 (Demo1)
```bash
cd demo1
python demo1.py
```
**体验内容**：软件缺陷预测的完整机器学习流水线  
**预期时间**：3-5分钟  
**输出文件**：训练图表、模型文件、预测结果

#### 🤖 第二步：NLP测试生成 (Demo2)
```bash
cd demo2
python demo2.py
```
**体验内容**：三种NLP方案的测试用例生成对比  
**预期时间**：2-3分钟  
**特色功能**：中文需求转Gherkin测试用例

#### 💡 第三步：提示工程入门 (Demo3)
```bash
cd demo3
# 需要先配置API密钥
python demo3.py
```
**体验内容**：Zero-shot vs Few-shot提示技术对比  
**预期时间**：1-2分钟  
**前置条件**：需要魔塔API密钥

#### 🔗 第四步：知识图谱RAG (Demo8)
```bash
cd demo8
python demo8.py
```
**体验内容**：交互式智能测试助手  
**预期时间**：5-10分钟  
**特色功能**：知识检索、相似度分析、RAG演示

## 🔑 API密钥配置

### 魔塔社区API (Demo3-5需要)

1. **注册账号**：访问 https://www.modelscope.cn/home
2. **申请API**：访问 https://www.modelscope.cn/my/myaccesstoken
3. **配置密钥**：在对应demo的`client.py`文件中设置：
   ```python
   # 在client.py中找到这一行并替换
   api_key = "your-api-key-here"  # 替换为您的实际API密钥
   ```

### API额度说明
- **免费额度**：每天2000次调用
- **使用模型**：DeepSeek-V3 (性能优秀)
- **调用成本**：完全免费

## 📋 Demo功能速览

| Demo | 名称 | 核心技术 | 运行时间 | 依赖要求 | 推荐指数 |
|------|------|----------|----------|----------|----------|
| Demo1 | 软件缺陷预测 | 深度学习+PyTorch | 3-5分钟 | ⭐ 基础 | ⭐⭐⭐⭐⭐ |
| Demo2 | NLP测试生成器 | NLP+三种方案 | 2-3分钟 | ⭐ 基础 | ⭐⭐⭐⭐ |
| Demo3 | Zero/Few-shot提示 | 提示工程基础 | 1-2分钟 | ⭐⭐ API | ⭐⭐⭐⭐ |
| Demo4 | 角色/反向提示 | 高级提示工程 | 2-3分钟 | ⭐⭐ API | ⭐⭐⭐⭐ |
| Demo5 | 思维链提示 | 完整思维链 | 3-5分钟 | ⭐⭐ API | ⭐⭐⭐⭐⭐ |
| Demo6 | 数据集生成 | AI数据流水线 | 10-30分钟 | ⭐⭐ 网络 | ⭐⭐⭐⭐ |
| Demo7 | 模型微调 | Fine-tuning | 2-4小时 | ⭐⭐⭐ GPU | ⭐⭐⭐⭐⭐ |
| Demo8 | 知识图谱RAG | 向量嵌入+RAG | 5-10分钟 | ⭐ 基础 | ⭐⭐⭐⭐⭐ |
| Demo9 | 实际项目应用 | 综合技术 | 10-20分钟 | ⭐⭐ 综合 | ⭐⭐⭐⭐ |

**依赖要求说明**：
- ⭐ 基础：只需Python基础环境
- ⭐⭐ API：需要配置魔塔API密钥
- ⭐⭐⭐ GPU：需要GPU环境和额外依赖

## 🛠️ 常见问题解决

### Q1: 依赖安装失败
```bash
# 解决方案1：使用清华源
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 解决方案2：升级pip
python -m pip install --upgrade pip

# 解决方案3：使用conda
conda install pytorch pandas numpy scikit-learn matplotlib seaborn
```

### Q2: API调用失败
```bash
# 检查网络连接
ping www.modelscope.cn

# 检查API密钥配置
# 确保在client.py中正确设置了api_key
```

### Q3: 模型下载慢
```bash
# 设置Hugging Face镜像源
export HF_ENDPOINT=https://hf-mirror.com

# 或在Python代码中设置
import os
os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"
```

### Q4: GPU相关问题
```bash
# 检查CUDA是否可用
python -c "import torch; print(torch.cuda.is_available())"

# 如果没有GPU，Demo7可以使用CPU模式（速度较慢）
```

## 🎓 学习建议

### 初学者 (第一次接触AI测试)
1. **Demo1** → **Demo2** → **Demo8** 
2. 重点理解：机器学习基础 + NLP应用 + 知识图谱
3. 跳过：Demo3-5 (需要API), Demo6-7 (较复杂)

### 进阶用户 (有AI基础)
1. **Demo3** → **Demo4** → **Demo5** → **Demo6**
2. 重点理解：提示工程技术 + 数据集构建
3. 配置：魔塔API密钥

### 专家用户 (深度学习经验)
1. **Demo7** → **Demo8** → **Demo9**
2. 重点理解：模型微调 + 知识图谱 + 综合应用
3. 环境：GPU + 完整依赖

## 📞 获取帮助

### 技术支持
- **GitHub Issues**：提交技术问题和bug报告
- **课程资源**：查看doc目录下的详细课程文档
- **API支持**：访问魔塔社区获取API使用帮助

### 学习资源
- **理论基础**：doc目录包含完整的理论课程
- **实践案例**：每个demo都有详细的README说明
- **技术文档**：查看各demo的技术实现细节

---

🎉 **开始您的AI测试技术学习之旅吧！**
