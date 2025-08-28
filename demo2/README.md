# 需求到测试——基于NLP的测试用例生成器

## 📖 项目简介

基于自然语言处理（NLP）技术的智能测试用例生成器，将中文需求描述自动转换为Gherkin格式测试用例。

## 🛠️ 三种实现方案

### 方案A：基于规则 + 关键词匹配（rule_based.py）
- **适合**：初学者
- **依赖**：无需额外安装
- **原理**：正则表达式匹配关键词模式
- **文件**：`rule_based.py`

### 方案B：基于预训练模型（huggingface_based.py）
- **适合**：进阶用户
- **依赖**：`pip install transformers torch`
- **原理**：中文BERT模型进行实体识别
- **文件**：`huggingface_based.py`
- **模型下载**：
    ``` bash
    git clone https://gitee.com/hf-models/bert-base-chinese-ner.git
    git lfs install
    git lfs pull
    ```

### 方案C：基于魔塔大模型API（llm_api_based.py）
- **适合**：追求效果
- **依赖**：`pip install openai` + 魔塔API密钥
- **原理**：调用魔塔社区DeepSeek-V3模型（每天免费2000次）
- **文件**：`llm_api_based.py`

## 🚀 使用方法

### 环境准备
```bash
# 安装依赖（根据需要）
pip install transformers torch  # 方案B需要
pip install openai             # 方案C需要

# 方案B模型下载（可选，首次运行会自动下载）
git clone https://gitee.com/hf-models/bert-base-chinese-ner.git
```

### API配置（可选）
如需使用方案C（LLM API），请在`demo2.py`文件开头配置API密钥：
```python
OPENAI_API_KEY = "sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"  # 填入您的API密钥
```

### 运行程序
```bash
# 运行主程序（交互模式）
python demo2.py

# 单独测试各方案
python src/rule_based.py          # 方案A
python src/huggingface_based.py   # 方案B
python src/llm_api_based.py       # 方案C
```

## 📁 项目结构

```
demo2/
├── demo2.py                 # 主程序入口
├── src/                     # 源代码目录
│   ├── rule_based.py        # 方案A：基于规则匹配
│   ├── huggingface_based.py # 方案B：基于预训练模型
│   ├── llm_api_based.py     # 方案C：基于LLM API
└── README.md                # 说明文档
```

## 📝 输入输出示例

### 输入需求
```
用户在登录页面输入正确的用户名和密码，点击登录按钮后，应跳转到首页。
如果用户名错误，则提示"用户名不存在"。
如果密码错误，则提示"密码错误"。
```

### 输出结果
```gherkin
Feature: 用户登录功能

  Scenario: 正常流程
    Given 用户在登录页面
    When 在登录页面输入正确的用户名和密码点击登录按钮
    Then 跳转到首页

  Scenario: 异常情况-用户名错误
    Given 用户在登录页面
    When 当用户名错误时
    Then 提示"用户名不存在"

  Scenario: 异常情况-密码错误
    Given 用户在登录页面
    When 当密码错误时
    Then 提示"密码错误"
```

## 🎯 使用流程

1. **环境准备**：
   - 打开命令行窗口
   - 进入项目目录：`cd demo2`

2. **选择运行方式**：
   - **演示模式**：`python demo2.py` （自动演示所有方案）
   - **交互模式**：`python demo2.py --interactive` （手动选择方案）
   - **单独测试**：`python rule_based.py` 等

3. **安装依赖**（按需）：
   - 方案B：`pip install transformers torch`
   - 方案C：`pip install openai`

4. **输入需求**：按提示输入中文需求描述
5. **获取结果**：查看生成的Gherkin格式测试用例

## 💡 注意事项

- **方案A**：无需网络，适合离线使用
- **方案B**：首次运行需要下载模型文件，可提前使用 `git clone https://gitee.com/hf-models/bert-base-chinese-ner.git` 下载
- **方案C**：需要魔塔大模型API密钥和网络连接，每天免费2000次调用，可在代码开头配置或运行时输入
- **环境要求**：建议在conda环境中运行
- **编码格式**：确保支持中文UTF-8编码

## 🎓 学习目标

通过此项目掌握：
- NLP技术在软件测试中的应用
- 正则表达式和文本处理技术
- 预训练模型的使用方法
- API调用和错误处理
- Gherkin格式和BDD测试思想
