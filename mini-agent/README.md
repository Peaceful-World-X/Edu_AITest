# Mini-Agent

![Mini-Agent 架构图](docs/images/minimal-agent-overview.png)

## 一、项目介绍与功能

Mini-Agent 是一个使用 Python 编写的轻量级智能体框架。它将大语言模型、工具调用、会话管理和运行记录组合在一起，可用于学习智能体原理，也可作为开发代码助手、研究助手等应用的基础。

主要功能如下：

| 功能 | 说明 |
|---|---|
| 终端对话 | 提供可直接使用的命令行聊天界面，回答内容支持流式输出和 Markdown 渲染 |
| Web 对话 | 内置基于 FastAPI 的聊天服务和 Web UI，支持 SSE 流式响应 |
| 工具调用 | 内置文件读取、写入、编辑、搜索、Shell 命令、Web 搜索和网页提取工具 |
| 权限控制 | 终端版会在写文件、执行命令等非只读操作前请求用户授权 |
| 会话管理 | 自动保存会话，可在下次启动时选择并恢复历史会话 |
| 子智能体 | 可将任务并发分派给多个子智能体，并在父会话中保留完整记录 |
| MCP | 可通过 stdio 或 Streamable HTTP 接入外部 MCP 服务器及其工具 |
| Skills | 按需加载 `.minimal_agent/skills/` 中符合 Agent Skills 规范的技能 |
| 上下文管理 | 可向模型注入 Git 状态、目录树和自定义环境信息 |
| 推理与审计 | 支持模型推理内容、Token 用量、执行时间线和 LLM 调用审计 |

## 二、使用方法

首次使用前请安装 Node.js，然后在 Windows PowerShell 中执行以下步骤。

### 1. 初始化环境

```powershell
# 安装 Python 3.11 和项目依赖到 D:\Code\Edu_AITest\.venv
cd D:\Code\Edu_AITest
.\00_环境安装\setup.bat

# 安装并构建 Web UI
cd .\mini-agent\web
npm install
npx vite build

# 将 Web UI 复制到 Python 服务
$staticDir = "..\minimal_agent\src\minimal_agent\server\static"
New-Item -ItemType Directory -Force $staticDir | Out-Null
Copy-Item ".\dist\*" $staticDir -Recurse -Force
```

Web UI 只需在首次使用或前端代码变更后重新构建。

### 2. 配置密钥

编辑 `D:\Code\Edu_AITest\.env`：

```dotenv
AGNES_API_KEY=your-api-key
```

### 3. 启动应用

```powershell
cd .\mini-agent

# 终端对话
python .\cli\main.py

# SWE Agent：代码操作
python .\example\swe_agent\main.py

# Research Agent：资料研究
python .\example\research_agent\main.py
```

两个 Web Agent 任选一个启动，然后访问 <http://localhost:8000>；API 文档位于 <http://localhost:8000/docs>。按 `Ctrl+C` 停止服务。

## 三、项目树

```text
mini-agent/
├── cli/                              # 可直接对话的终端客户端
│   ├── main.py                       # CLI 启动入口
│   ├── app.py                        # 创建智能体并选择或恢复会话
│   ├── repl.py                       # 交互循环、命令处理和权限确认
│   └── render.py                     # 终端流式输出与 Markdown 渲染
├── minimal_agent/                    # 核心 Python 包
│   ├── src/minimal_agent/
│   │   ├── agent/                    # 智能体、上下文和会话管理
│   │   ├── context_sources/          # Git、目录树等上下文源
│   │   ├── llm/                      # 模型请求、流式响应和推理处理
│   │   ├── server/                   # FastAPI 服务与 API 路由
│   │   ├── skills/                   # Skills 发现与加载
│   │   └── tools/                    # 内置工具、MCP 和工具调度
│   ├── tests/                        # 核心包自动化测试
│   ├── pyproject.toml                # 核心包及开发依赖配置
│   └── uv.lock                       # 核心包依赖锁定文件
├── example/
│   ├── swe_agent/                    # 代码助手 Web 示例
│   └── research_agent/               # 研究助手 Web 示例
├── web/                              # React + TypeScript Web UI
│   ├── src/                          # 页面、组件、主题和 API 客户端
│   └── package.json                  # 前端脚本与依赖
├── docs/images/                      # README 图片资源
├── Makefile                          # Web UI 构建命令
└── README.md                         # 项目中文说明
```
