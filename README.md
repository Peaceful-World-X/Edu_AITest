# 🚀 AITest：智能化软件测试技术演示项目

> 🤖 AI/Agent for Testing

这是一门面向未来软件测试的 AI/Agent 实战课程。课程从传统软件测试出发，按照以下路径循序渐进地展开：

**🧭 学习路线：测试基础 → LLM → Agent → 智能测试**

通过理论讲解、可运行的开源案例和项目实践，讲解大模型原理、提示工程、RAG、Tools、MCP、Skills 和 Workflow 等核心技术，将“会用 AI”进一步提升为“会构建 Agent”。

🎯 **课程目标：** 独立完成一个面向软件测试场景的个人 Agent，实现从需求分析、用例设计到测试执行的智能化实践，真正做到 **“一人一 Agent，一人一项目，一人一成果”**。

## 🔗 常用 AI 资源

### 🇨🇳 国内常用 AI 助手

- [通义千问（Qwen）](https://chat.qwen.ai)
- [DeepSeek](https://chat.deepseek.com)
- [Kimi](https://www.kimi.com)
- [豆包](https://www.doubao.com)
- [智谱清言（GLM）](https://chat.z.ai)

### 🌍 国外常用 AI 助手

- [ChatGPT](https://chatgpt.com)
- [Claude](https://claude.ai)
- [Gemini](https://gemini.google.com)
- [Grok](https://grok.com)

### 🧰 AI 模型库与工具

- [ModelScope 魔搭社区](https://modelscope.cn/models)：查找、下载和体验开源模型
- [OpenRouter](https://openrouter.ai/models)：查看并调用不同厂商的模型
- [Can I Run AI?](https://www.canirun.ai/models)：评估本地设备运行 AI 模型的能力

### 📊 AI 模型榜单

- [Artificial Analysis](https://artificialanalysis.ai/zh/models)：对比主流模型的性能、速度与价格

---

# 00_环境安装

```bash
# 1.安装 VScode
https://code.visualstudio.com/Download
# 验证 VScode
code --version

# 2.安装 Git
https://git-scm.com/install/windows
# 验证 Git 
git --version

# 3.安装 npm
https://nodejs.org/zh-cn/download
# 验证 npm
npm --version

# 4.下载项目代码
git clone https://gitee.com/Peaceful-World-X/Edu_AITest.git
cd Edu_AITest

# 5.安装项目环境
双击 00_环境安装 中的 setup.bat
显示 ✅️环境安装成功！ 

# 6.培训其他文件、模型、所有软件下载
https://bhpan.buaa.edu.cn/link/AA07123E1B5BDC452E9627693C84C54747

# ==============================================================
# 刷新命令行环境变量（在每次安装完软件但是不显示的时候尝试）
$env:Path = [Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [Environment]::GetEnvironmentVariable("Path","User")
```

## 申请大模型API（免费）
- Dahl：https://inference.dahl.global/
- Agnes-ai：https://platform.agnes-ai.com/settings/apiKeys
- 魔搭社区：https://modelscope.cn/my/access/token
- 阿里百炼：https://bailian.console.aliyun.com?tab=costing-balance#/costing-balance/free-quota
- 商汤日日新：https://platform.sensenova.cn/console

## 其他安装建议
1. 电脑没有PowerShell参考：https://learn.microsoft.com/zh-cn/powershell/scripting/install/install-powershell-on-windows

---

# 01_测试基础
- AI4SE 行业现状调查报告 (2026年)
- 人工智能产业发展研究报告 (2025年)
- 斯坦福人工智能指数报告 (2026年)
- GB. 系统与软件工程 软件测试 第1部分：概念和定义. (2020).
- GB. 系统与软件工程 软件测试 第2部分：测试过程. (2020).
- GB. 系统与软件工程 软件测试 第3部分：测试文档. (2020).
- GB. 系统与软件工程 软件测试 第4部分：测试技术. (2020).
- GB. 系统与软件工程 软件测试 第5部分：关键字驱动测试. (2024).
- GJB. 军用软件测试指南. (2004).


# 02_LLM基础
- https://datawhalechina.github.io/happy-llm
- https://datawhalechina.github.io/llm-cookbook

## 人工智能 Artificial Intelligence（AI）
让机器具备感知、理解、学习、推理与决策等智能能力的技术总称。
- https://www.runoob.com/ai/ai-into.html
- https://www.runoob.com/ai/agi-intro.html

## 神经网络 Neural Network (NN)
LLM 本质上也是一个参数量非常巨大的神经网络。
- https://www.runoob.com/ml/ml-structure-of-neural-networks.html
- https://www.runoob.com/ml/ml-loss-function-and-gradient.html
- 在线演示: http://playground.tensorflow.org
- 参数教程: [TensorFlow游乐场](./02_LLM基础/TensorFlow游乐场.pdf)
- 本地运行: [01-Neural_Network](./02_LLM基础/01-Neural_Network.ipynb)   

## 大语言模型 Large Language Model（LLM）

以文本为主要输入输出，具备理解、生成、推理、代码等能力。
- https://www.runoob.com/ai-agent/ai-agent-llm.html
- 在线演示（GPT）：https://bbycroft.net/llm
- 在线演示（Transformer）：https://poloclub.github.io/transformer-explainer
- 本地演示：[02-Transformer](./02_LLM基础/02-Transformer.ipynb)

```bash
.\.venv\Scripts\activate
cd 02_LLM基础
python offline_chat.py
python online_chat.py
```

## 多模态大模型 Multimodal Large Language Model（MLLM）
从“只理解文本”扩展到同时理解图像、音频、视频等多种模态。
- https://www.runoob.com/ai-agent/llm-multimodal.html
```bash
.\.venv\Scripts\activate
cd 02_LLM基础
python image_gen.py
python video_gen.py
```
---

# 03_Agent基础

## 智能体 Agent
- https://datawhalechina.github.io/hello-agents
- https://bojieli.github.io/ai-agent-book
- https://www.runoob.com/ai-agent/ai-agent-tutorial.html
- https://www.runoob.com/opencode/opencode-tutorial.html

```bash
# 安装 opencode cli
npm install -g opencode-ai
opencode --version

# 安装 workbuddy（日常）
https://www.workbuddy.cn/
# 安装 opencode desktop（编程）
https://opencode.ai/zh/download/stable/windows-x64-nsis
# 安装 cc-switch
https://www.ccswitch.io/zh/download
# 安装 trae desktop（编程）
https://www.trae.cn/ide/download

# 安装 claude code
npm install -g @anthropic-ai/claude-code
# claude 教程
https://my.feishu.cn/wiki/Takxwov60iO5OOkOmpEcpOGynac
# 安装 codex
npm install -g @openai/codex
# codex 教程
https://my.feishu.cn/wiki/OCY5wzbGhiLDr8kMulkcLLuSnQd

```

## 提示词工程 Prompt Engineering
- 提示工程指南：https://www.promptingguide.ai/zh
- https://www.runoob.com/ai-agent/prompt-engineering.html

## RAG 知识库（Retrieval Augmented Generation，检索增强生成）
https://www.runoob.com/ai/ai-rag.html
- 在线演示: https://jishuba.cn/rag-visualizer/

## Tools 工具（Tool Calling）
- https://www.runoob.com/ai-agent/ai-agent-function-calling.html

```bash
.\.venv\Scripts\activate
cd 03_Agent基础
python online_chat_plus.py
# 或者
.\.venv\Scripts\python.exe .\03_Agent基础\online_chat_plus.py
```

## MCP 服务（Model Context Protocol，模型上下文协议）
- https://www.runoob.com/np/mcp-protocol.html

## Skills 技能
- https://www.runoob.com/skills/how-skills-work.html
- https://docs.trae.cn/ide_best-practice-for-how-to-write-a-good-skill
1. Skills 仓库
   - https://skillsmp.com/
   - https://skills.sh/
2. 安装天气 skill
   - 地址：https://skills.sh/steipete/clawdis/weather
3. 演示自定义测试流程的 skill
   - 算法仓库：https://gitee.com/TheAlgorithms/Python
4. 编写一个 skill

## Memory 记忆
- https://www.runoob.com/ai-agent/ai-agent-memory-system-design.html

## Workflow 工作流
- https://www.runoob.com/ai-agent/ai-workflow.html

## 模型微调
- https://www.runoob.com/ai/ai-fine-tuning.html

## 工程理念
- 提示词工程 Prompt Engineering（2022 ~ 2024）
- https://www.runoob.com/ai-agent/prompt-engineering.html
- 上下文工程 Context Engineering（2025）
- https://www.runoob.com/ai-agent/agent-context-engineering.html
- 驾驭工程 Harness Engineering （2026 年初）
- https://www.runoob.com/ai-agent/harness-engineering.html
- 循环工程 Loop Engineering （2026 年中）
- https://www.runoob.com/ai-agent/loop-engineering.html
---

# 04_智能测试
- 构建个人 agent 测试助手：mini-agent

