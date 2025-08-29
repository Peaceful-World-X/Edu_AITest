# 🚀 AITest - 智能化软件测试技术演示项目

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![AI](https://img.shields.io/badge/AI-Powered-orange.svg)](https://github.com)

##

AITest是一个全面的智能化软件测试技术演示项目，涵盖了从机器学习基础到高级AI技术在软件测试领域的应用。项目通过9个递进式演示案例，展示了现代AI技术如何革命性地改进软件测试流程。

## 🌟 环境配置指南

### 1. 必备开发环境

#### 必需软件下载地址
- **Python 3.10.3**: [https://mirrors.aliyun.com/python-release/windows/python-3.10.3.exe](https://mirrors.aliyun.com/python-release/windows/python-3.10.3.exe)
- **VS Code**: [https://code.visualstudio.com/](https://code.visualstudio.com/)

#### 安装步骤
1. **安装Python**
   - 下载并运行Python安装程序
   - ✅ 勾选 "Add Python to PATH"
   - 选择 "Install Now"

2. **安装VS Code**
   - 下载并安装VS Code
   - 推荐安装Python扩展

3. **安装依赖包**
   ```bash
   pip install torch pandas numpy matplotlib seaborn scikit-learn
   ```

### 2. 项目依赖安装
```bash
# 方式1：使用pip安装（推荐清华源）
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 方式2：使用conda环境包
# 解压 aitest-win-64.tar.gz 并导入conda环境
```

### 3. 培训课程资源
- **课程代码**：https://bhpan.buaa.edu.cn/link/AAEB542D0D3B3940AEB2E96D40BADC4819

### 4. 魔塔大模型API申请（免费额度2000次/天）
1. **注册账号**：https://www.modelscope.cn/home
2. **申请API**：https://www.modelscope.cn/my/myaccesstoken
3. **使用模型**：https://www.modelscope.cn/models

## 🎯 项目架构

### 技术演进路径
```
基础技术 → 提示工程 → 数据构建 → 模型训练 → 知识增强 → 实际应用
   ↓           ↓           ↓           ↓           ↓           ↓
 Demo1-2    Demo3-5     Demo6       Demo7       Demo8       Demo9
```

### 核心技术栈
- **机器学习**：PyTorch, scikit-learn, pandas, numpy
- **大语言模型**：OpenAI API, 魔塔社区API, Transformers
- **数据处理**：pandas, numpy, matplotlib, seaborn
- **知识图谱**：自研向量嵌入, RAG检索增强生成
- **模型微调**：Unsloth, LoRA, QLoRA

## 📚 演示案例详解

### 🔬 Demo1: 软件缺陷预测机器学习项目
**解决问题**：基于软件质量特征预测模块缺陷
**智能化技术**：深度学习 + PyTorch神经网络
**核心特色**：
- 完整的ML流水线（数据生成→训练→评估→预测）
- 8维软件质量特征分析
- 丰富的可视化图表（训练历史、混淆矩阵、预测分布）
- 纯PyTorch实现，避免版本兼容问题

### 🤖 Demo2: 需求规格化转换器——基于NLP的需求标准化工具
**解决问题**：自然语言需求转换为规格化需求描述
**智能化技术**：自然语言处理 + 三种实现方案
**核心特色**：
- **方案A**：规则+关键词匹配（适合初学者）
- **方案B**：预训练模型+Hugging Face（适合进阶）
- **方案C**：魔塔大模型API（效果最佳）
- 将自然语言转换为Gherkin格式的规格化需求描述

### 💡 Demo3: 无案例、少案例提示 - 提示词方法对比演示
**核心目标**：对比不同提示词方法的模型输出效果
**智能化技术**：基础提示工程（Zero-shot & Few-shot）
**核心特色**：
- Zero-shot：基础方法效果基准
- Few-shot：示例引导的改进效果
- 为后续高级技术做效果对比铺垫
- 观察格式一致性和内容完整性差异

### 🎭 Demo4: 角色提示、反向提示 - 提示词方法进阶对比
**核心目标**：展示进阶提示技术相比基础方法的显著提升
**智能化技术**：进阶提示工程技术
**核心特色**：
- 角色提示：专业性的显著提升
- 反向提示：结构化推理的改进
- 相比Demo3基础方法的明显优势
- 为思维链技术的强大效果做进一步铺垫

### 🧠 Demo5: 思维链提示 - 展示提示工程技术的巅峰效果
**核心目标**：验证思维链技术的革命性优势
**智能化技术**：完整思维链（Chain-of-Thought）
**核心特色**：
- 超长提示词（8000+字符）实现质的飞跃
- 五阶段系统化分析，模拟专家思维过程
- 相比所有前面方法的压倒性优势
- 展现提示工程技术的最高水平和强大潜力

### 📊 Demo6: 测试数据集智能生成 - AI驱动的训练数据构建
**解决问题**：构建高质量测试用例训练数据集
**智能化技术**：AI驱动的数据生成流水线
**核心特色**：
- 从GitHub自动获取C语言代码
- AI驱动的代码修正、需求生成、变异注入
- 多格式数据集输出（Alpaca、思维链）
- 图形化界面操作

### 🎓 Demo7: 垂类模型训练 - 测试用例生成专用模型微调
**解决问题**：训练专用的测试用例生成AI模型
**智能化技术**：模型微调（Fine-tuning）
**核心特色**：
- 基于Demo6数据集的模型微调
- Unsloth高效微调框架
- LoRA参数高效微调技术
- 常规微调vs思维链微调对比

### 🔗 Demo8: 知识图谱嵌入与RAG演示 - 智能测试助手
**解决问题**：基于知识图谱的智能测试用例生成
**智能化技术**：知识图谱嵌入 + RAG检索增强生成
**核心特色**：
- 测试领域知识图谱构建
- 向量嵌入与语义相似度计算
- RAG检索增强生成系统
- 交互式智能测试助手

### 🛠️ Demo9: 实际项目应用 - 多功能字符串分析器测试
**解决问题**：实际项目的完整测试方案
**智能化技术**：综合应用前述所有技术
**核心特色**：
- C语言和Python双语言实现
- 完整的需求分析和测试设计
- 综合运用多种AI测试技术
- 实际工程项目案例

## 🎯 提示工程技术效果对比重点

### 📊 Demo3-5提示词方法效果递进展示

本项目的一大亮点是通过Demo3、Demo4、Demo5展示了提示工程技术的效果递进，特别突出了**思维链技术的强大威力**：

#### 🔄 技术效果递进路径
```
Demo3: 基础方法对比 → Demo4: 进阶技术提升 → Demo5: 思维链技术巅峰
   ↓                    ↓                      ↓
简单直接的输出      专业性显著提升        系统化深度分析
格式可能不统一      结构化推理改进        专家级完整方案
```

#### 🏆 思维链技术的革命性优势
- **质的飞跃**：不是简单的改进，而是推理能力的根本性突破
- **系统化思维**：五阶段完整分析，确保无遗漏的专业级分析
- **专家级输出**：真正达到资深专家的分析水平和方案质量
- **可见推理过程**：让AI的思考过程完全透明和可控

#### 💡 学习建议
强烈建议按顺序体验Demo3→Demo4→Demo5，亲身感受提示工程技术效果的巨大差异，特别是思维链技术带来的震撼效果。

## 🔧 快速开始

### 1. 环境准备
```bash
# 克隆项目
git clone <repository-url>
cd AITest

# 安装依赖
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 2. 配置API密钥
在需要使用大模型API的演示中（Demo3-5），请在对应的`client.py`文件中配置您的API密钥：
```python
# 魔塔社区API配置
api_key = "your-api-key-here"
```

### 3. 运行演示
```bash
# 运行任意演示，例如：
cd demo1
python demo1.py

# 或运行Jupyter Notebook版本
jupyter notebook demo1.ipynb
```

## 📋 项目结构
```
AITest/
├── README.md                    # 项目总说明
├── requirements.txt             # 依赖包列表
├── demo1/                       # 软件缺陷预测ML项目
├── demo2/                       # NLP测试用例生成器
├── demo3/                       # Zero-shot & Few-shot提示
├── demo4/                       # 角色提示 & 反向提示
├── demo5/                       # 思维链提示
├── demo6/                       # 测试数据集智能生成
├── demo7/                       # 垂类模型训练
├── demo8/                       # 知识图谱嵌入与RAG
├── demo9/                       # 实际项目应用
└── doc/                         # 课程文档和资料
    ├── 第1章 智能技术基础/
    ├── 第2章 基于提示工程的LLM应用/
    ├── 第3章 软件测试基础/
    ├── 第4章 借助AI的测试需求分析/
    ├── 第5章 借助AI进行测试设计/
    └── 第6章 知识图谱潜入/
```

## 🎓 学习路径建议

### 初学者路径
1. **Demo1** - 了解机器学习在测试中的应用
2. **Demo2** - 学习NLP技术进行需求规格化转换
3. **Demo3** - 体验基础提示工程方法的效果对比

### 进阶路径（提示工程技术递进对比）
4. **Demo4** - 观察进阶提示技术相比基础方法的显著提升
5. **Demo5** - 体验思维链技术的革命性强大效果 ⭐**重点推荐**
6. **Demo6** - 了解AI数据集构建方法

### 专家路径
7. **Demo7** - 学习模型微调技术
8. **Demo8** - 掌握知识图谱和RAG技术
9. **Demo9** - 综合应用所有技术

### 🌟 特别推荐学习路径：提示工程技术对比
**Demo3 → Demo4 → Demo5** 连续学习，深度体验提示工程技术的效果递进：
- Demo3：建立基础方法的效果认知
- Demo4：感受进阶技术的明显改进
- Demo5：震撼体验思维链技术的强大威力

## 🔬 技术特色

### 1. 渐进式学习设计
- 从基础机器学习到高级AI技术
- 每个演示都有完整的README和代码注释
- 技术难度逐步递增，便于学习

### 2. 实用性导向
- 所有演示都基于真实的测试场景
- 提供完整的可运行代码
- 包含详细的使用说明和最佳实践

### 3. 多技术栈覆盖
- 传统机器学习 + 深度学习
- 自然语言处理 + 大语言模型
- 提示工程 + 模型微调
- 知识图谱 + 检索增强生成

### 4. 中文友好
- 完整的中文文档和注释
- 中文测试案例和需求
- 适合中文环境的AI应用

## 📊 应用价值

### 教育培训
- **课程教学**：完整的AI测试技术课程体系
- **实践训练**：丰富的动手实践案例
- **技能评估**：多层次的技术能力评估

### 工业应用
- **测试自动化**：AI驱动的测试用例生成
- **质量保证**：智能化的软件质量评估
- **效率提升**：大幅减少手工测试设计时间

### 研究开发
- **技术研究**：AI在软件测试领域的前沿探索
- **工具开发**：智能测试工具的原型开发
- **标准制定**：AI测试技术的标准化参考

## 🤝 贡献指南

欢迎提交Issue和Pull Request来改进项目：

1. Fork本项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启Pull Request

## 📄 许可证

本项目采用MIT许可证 - 查看 [LICENSE](LICENSE) 文件了解详情

## 📞 联系方式

如有问题或建议，请通过以下方式联系：
- 提交GitHub Issue
- 发送邮件至项目维护者

---

⭐ 如果这个项目对您有帮助，请给我们一个Star！
