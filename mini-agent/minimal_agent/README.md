# minimal_agent：使用指南

`minimal_agent` 是构建智能体的核心库。本手册说明其安装、模型配置、会话、工具、MCP、子智能体、Skills、审计和上下文管理能力。

它基于 OpenAI SDK（可连接任意 OpenAI 兼容 API）、Pydantic Schema 与 `asyncio` 并发机制实现。

## 安装

要求 Python >= 3.11。

```bash
pip install mini-agent-kit
# 安装内置 Web UI 服务能力：
pip install "mini-agent-kit[server]"
```

PyPI 发行包名为 `mini-agent-kit`，Python 导入名为 `minimal_agent`：

```python
from minimal_agent import Agent
```

通过环境变量或工作目录中的 `.env` 配置模型提供商和密钥，详见[配置提供商](#配置提供商)：

```bash
LLM_BACKEND=openai
LLM_BACKEND_API_KEY=sk-...
```

## 快速开始

创建一个依赖 `minimal_agent` 的项目，配置需要的工具并启动智能体：

```python
# my_app.py
from pathlib import Path

from minimal_agent import LLM, Agent, App, Settings
from minimal_agent.tools.builtin import ReadFile, RunShell

settings = Settings()
workspace = Path.cwd()

llm = LLM(
    model=settings.LLM_MODEL,
    backend=settings.LLM_BACKEND,
)

agent = Agent(
    llm=llm,
    tools=[
        ReadFile(workspace_root=workspace, read_timestamps={}),
        RunShell(workspace_root=workspace),
    ],
    workspace_root=workspace,
)

app = App(agents=agent)          # 也可以传入 {"swe": swe_agent, "research": research_agent}

if __name__ == "__main__":
    app.serve()                  # → http://localhost:8000
```

这会启动带内置聊天 Web UI 的 HTTP 智能体服务：一个进程、一个端口，不需要 Node。`App` 需要 server extra（`pip install "mini-agent-kit[server]"`）。执行 `python my_app.py` 后，聊天界面位于 `/`，JSON API 位于 `/api`，交互式文档位于 `/docs`。响应通过 SSE 流式返回；会话会持久化到磁盘，重启后可以继续使用。

`App` 继承自 `FastAPI`，因此路由、中间件、`lifespan` 和 `uvicorn my_app:app --reload` 都可照常使用。如需自行驱动智能体循环而不是启动服务，请参考[流式响应](#流式响应)的 `async for message in agent.run(...)` 写法。

## 导入方式

导入接口分为两层：

- **顶层包**：覆盖构建、运行和服务智能体的常见需求，包括 `Agent`、`LLM`、`Settings`、`settings`、`Backend`、`Message`、`Role`、`App`，以及自定义工具扩展点 `BaseTool`、`ToolContext`。
- **子模块**：提供完整的进阶接口。

内置工具从 `minimal_agent.tools.builtin` 按**名称**导入，而不是依赖模块布局：

```python
from minimal_agent import LLM, Agent, BaseTool, ToolContext
from minimal_agent.tools.builtin import ReadFile, Grep, RunShell
```

| 模块 | 内容 |
|---|---|
| `minimal_agent.llm` | `ReasoningConfig`、`StreamChunk`、`LLMTool` 与内容片段（`TextPart`、`ImagePart` 等） |
| `minimal_agent.tools.builtin` | 全部内置工具及其输入 Schema |
| `minimal_agent.audit` | 会话审计：`session_runs`、`reconstruct_call`、`read_events` 等 |
| `minimal_agent.context_sources` | `ContextSource` 协议、`Placement` 和内置上下文源 |
| `minimal_agent.agent` | `SessionConfigMismatchError`、`MessageStore` 与 Scope 内部实现 |

`from minimal_agent import LLM` 与 `from minimal_agent.llm import LLM` 会解析到同一个对象；推荐日常使用较短的顶层导入。

## 配置提供商

LLM 门面通过 `Backend` 枚举与任何 OpenAI 兼容提供商通信。可在 `LLM` 上选择后端与模型，并通过环境变量提供凭据：

```python
from minimal_agent import LLM, Backend

llm = LLM(model="gpt-4o-mini", backend=Backend.OPENAI)
```

### 环境变量

配置由 `pydantic-settings` 在 `settings` 中加载：先读取进程环境变量，再读取工作目录 `.env`。当 `LLM` 构造器没有传入对应参数时，将使用这些默认值。

| 变量 | 用途 |
|---|---|
| `LLM_BACKEND` | 提供商：`openai`（默认）、`openrouter`、`anthropic` 或 `localhost` |
| `LLM_BACKEND_API_KEY` | 当前后端使用的 API 密钥 |
| `LLM_BACKEND_BASE_URL` | 覆盖提供商 Base URL；`localhost` 必填 |
| `LLM_MODEL` | 默认模型名，默认为 `gpt-4o-mini` |
| `LLM_BACKEND_SITE_URL` / `LLM_BACKEND_APP_NAME` | OpenRouter 排行榜归因信息；其他后端忽略 |
| `OPENAI_TIMEOUT` / `OPENAI_MAX_RETRIES` | 单次请求超时秒数与 SDK 重试次数 |

每个后端都有合理的默认 Base URL；显式设置 `LLM_BACKEND_BASE_URL` 或向 `LLM` 传入 `base_url=` 会覆盖默认值。

**密钥解析顺序。** 优先使用 `LLM_BACKEND_API_KEY`。若它为空，则按当前后端回退到 `OPENAI_API_KEY`、`OPENROUTER_API_KEY` 或 `ANTHROPIC_API_KEY`，因此已有 `.env` 文件仍可复用。`localhost` 不需要密钥，会发送 `not-needed`。

| 后端 | 密钥 | `LLM_MODEL` 示例 | 说明 |
|---|---|---|---|
| `openai` | `OPENAI_API_KEY` | `gpt-4o-mini` | 默认后端 |
| `openrouter` | `OPENROUTER_API_KEY` | `anthropic/claude-opus-4-5`、`openai/gpt-4o-mini` | 支持 OpenRouter 的任意模型 |
| `anthropic` | `ANTHROPIC_API_KEY` | `claude-opus-4-6`、`claude-sonnet-4-6` | Anthropic 的 OpenAI 兼容层会忽略 `response_format`、`seed` 等部分参数 |
| `localhost` | 无 | 服务端所需模型名 | 适用于 vLLM、llama.cpp、LM Studio、Ollama；必须设置 `LLM_BACKEND_BASE_URL`，例如 `http://localhost:8000/v1` |

OpenRouter 的最小 `.env` 示例：

```bash
LLM_BACKEND=openrouter
LLM_BACKEND_API_KEY=sk-or-...
LLM_MODEL=anthropic/claude-opus-4-5
```

构造器参数优先级高于环境变量。向 `LLM(...)` 传入 `api_key=`、`base_url=`、`timeout=` 或 `max_retries=` 可完全绕过 `settings`，适合在同一进程中连接多个提供商。

## 流式响应

默认情况下，`agent.run()` 每一步产出一条完整 `Message`。传入 `stream=True` 后，还会在 token 到达时产出增量 `StreamChunk`，适合实时显示回复。每次助手回复先产出其 chunks，再产出已提交到对话历史的 `Message`；工具结果步骤始终是普通 `Message`。

```python
from minimal_agent.llm import StreamChunk

async for item in agent.run(session.context, stream=True):
    if isinstance(item, StreamChunk):
        print(item.text, end="", flush=True)  # 实时 token
    elif item.role == Role.ASSISTANT and item.content:
        print()  # 助手回复已提交，结束当前行
```

Token 用量位于每轮的最终 chunk，因此 `on_usage` 在流式和非流式模式下行为一致。会话记账自动完成，`on_usage` 只是用于显示实时计数。

### 恢复会话

会话会自动持久化到磁盘。通过之前 `create_session()` 返回的 ID 恢复会话：

```python
session = await agent.load_session("20260408-143022-a1b2")
```

恢复时会根据持久化的工作区重新构建系统提示词，而不是重放旧提示词。如果会话创建时使用的模型、后端或工作区与当前配置不同，会抛出 `SessionConfigMismatchError`。

## 核心概念

![minimal-agent](../docs/images/minimal-agent-overview.png)

### Agent

`Agent` 是核心执行循环。它接收 LLM、工具列表以及定义行为的提示词；每次运行中，模型可以回复、调用工具，并根据工具结果继续推理，直到返回最终回答或达到限制。

### Session

会话是可恢复的对话容器，保存消息、配置快照、运行审计和每个会话的状态目录。通过 `agent.create_session()` 创建；通过 `agent.load_session()` 恢复。不要直接编辑会话文件，使用框架 API 保持审计记录一致。

### Context

`Context` 是模型可见消息的视图，底层 `MessageStore` 是持久化的完整记录。默认 `Context.project()` 返回全部消息；可继承它以限制窗口、过滤消息、插入摘要或脱敏内容。

### SessionView

工具和上下文源通过 `SessionView` 访问运行中的会话：`transcript` 可读取历史，`state_dir` 用于保存工具状态，`workspace_root` 表示可操作工作区。子智能体可通过 `ctx.session.spawn(...)` 启动并记录。

### Scope

Scope 将父会话与子智能体运行隔离。每个子智能体拥有自己的消息、调用日志和状态目录，但可从父会话的审计树中追溯。

### Tools

工具是模型调用外部世界的方式。内置工具包含文件读取、写入、编辑、搜索、运行 Shell、网页搜索和提取等。工具应声明输入 Schema、执行逻辑、是否需要用户授权，以及给模型和用户显示结果的方式。

### MCP 工具

`MCPToolProvider` 可通过 stdio 或 Streamable HTTP 连接 MCP 服务器，并在启动时把发现的工具注册到智能体。MCP 配置文件使用标准 `mcpServers` 格式；密钥可用 `${VAR}` 从环境变量展开。连接属于 provider 生命周期，因此必须在 `async with MCPToolProvider(...)` 块中运行智能体。

### 创建子智能体

子智能体用于将可并行的独立工作委派出去。父智能体可调用 spawn 工具，子智能体会使用独立 Scope 执行并返回摘要结果；完整消息、工具调用和审计仍会记录在子目录中。

创建子智能体时应限定任务边界、授予最小工具集合，并在父智能体中整合其结果。不要让多个子智能体同时写同一文件或使用相同外部副作用资源。

### 推理

某些模型会返回隐藏或可展示的推理内容。使用 `ReasoningConfig` 声明后端返回推理字段，例如：

```python
from minimal_agent.llm import ReasoningConfig

reasoning = ReasoningConfig(response_field="reasoning_content")
llm = LLM(model="qwen-model", reasoning_config=reasoning)
```

不同提供商字段不同，例如 OpenRouter 常用 `reasoning`，Qwen/DeepSeek 常用 `reasoning_content`。不支持推理的模型不应传入该配置。

### 可观测性与审计

每个会话会记录 `events.jsonl`、`runs.jsonl`、调用输入输出、工具执行和子智能体。审计 API 允许先快速列出运行，再展开某次运行或重建某次 LLM 调用：

```python
from minimal_agent.audit import session_runs, read_run, reconstruct_call

runs = session_runs(session.state_dir)
run = read_run(session.state_dir, runs[0].run_id)
call = reconstruct_call(session.state_dir, run.calls[0].call_id)
```

`session_runs()` 只读取每次运行的摘要索引；`read_run()` 展开完整调用、响应、延迟、用量、工具执行和子智能体；`reconstruct_call()` 会根据记录的哈希验证并重建一次调用的精确输入。对子智能体，传入其 `agents/<id>/` 状态目录即可使用同一套读取接口。

### 系统提示词

系统提示词定义智能体的身份、目标、边界和工具使用方式。它既可以是简单字符串，也可以从 Markdown 文件加载。提示词应明确输出语言、优先级、安全边界和完成条件；不要重复工具 Schema 中已有的信息。

### Skills

Skill 是包含 YAML frontmatter 的 Markdown 文件。frontmatter 中的 `name` 和 `description` 会先提供给模型；模型决定需要时，再调用内置 `skill` 工具加载完整 `SKILL.md`。这是一种渐进式披露机制：默认只消耗简短技能列表的 token。

## 构建自定义智能体

### 1. 编写行为提示词

将行为约束放在 Markdown 文件中，例如：

```markdown
# 工具使用

1. 在修改文件前先阅读相关文件。
2. 执行有副作用的操作前说明原因。
3. 无法验证时明确说明限制。

# 风格

- 使用简洁、可执行的中文。
- 引用文件时给出路径。
```

### 2. 构建智能体

```python
from pathlib import Path
from minimal_agent import Agent, LLM
from minimal_agent.tools.builtin import ReadFile, WriteFile, Grep, RunShell

workspace = Path.cwd()
llm = LLM(model="gpt-4o-mini")
agent = Agent(
    llm=llm,
    prompt=(workspace / "behavior.md").read_text(),
    tools=[
        ReadFile(workspace_root=workspace, read_timestamps={}),
        WriteFile(workspace_root=workspace),
        Grep(workspace_root=workspace),
        RunShell(workspace_root=workspace),
    ],
    workspace_root=workspace,
)
```

`workspace_root` 是工具与 Skills 的边界。应将其设为允许智能体读取、写入和执行命令的最小目录。

### 3. 编写自定义工具

自定义工具通常继承 `BaseTool`，使用 Pydantic 定义参数，并实现异步执行方法：

```python
from pydantic import BaseModel, Field
from minimal_agent import BaseTool, ToolContext


class WeatherArgs(BaseModel):
    location: str = Field(description="城市或地区名称")


class GetWeather(BaseTool[WeatherArgs]):
    name = "get_weather"
    description = "查询指定地点的天气。"
    args_schema = WeatherArgs

    async def run(self, args: WeatherArgs, ctx: ToolContext) -> str:
        return f"{args.location}: 晴，22°C"
```

工具可通过 `requires_confirmation()` 请求用户授权，并通过 `render_result_for_assistant(out)` 控制模型看到的结果。`ctx.session` 提供会话视图，用于读取历史、使用 `state_dir` 保存跨调用状态，或通过 `ctx.session.spawn(...)` 创建记录在案的子智能体。一个工具实例可能服务多个会话，因此不要把会话状态保存到工具构造器中。

### 4. 编写自定义上下文源

上下文源收集工作环境的动态信息。任何带 `name` 属性与异步 `gather()` 方法的对象都可以使用：

```python
from minimal_agent import SessionView


class PackageJsonSource:
    @property
    def name(self) -> str:
        return "packageJson"

    async def gather(self, session: SessionView) -> str | None:
        if session.workspace_root is None:
            return None
        pkg = session.workspace_root / "package.json"
        if not pkg.exists():
            return None
        return pkg.read_text()
```

将其传给智能体：

```python
agent = Agent(
    llm=llm,
    tools=[...],
    context_sources=[PackageJsonSource(), GitStatusSource()],
    workspace_root=workspace,
)
```

收集的内容会被包装为 `<context name="packageJson">...</context>`。通过类级 `placement` 决定收集时机：

| `placement` | 收集时机 | 注入位置 |
|---|---|---|
| `Placement.SESSION`（默认） | 会话首次 LLM 调用时一次 | 系统提示词，作为快照 |
| `Placement.RUN` | 每次 `agent.run()` 一次 | 合并到本轮用户消息 |
| `Placement.CALL` | 每次 LLM 调用前 | 尾部消息，每次刷新 |

没有 `placement` 属性时默认为 `Placement.SESSION`。对每轮之间变化的状态使用 `Placement.RUN`；仅在必须追踪智能体中途副作用时使用 `Placement.CALL`，因为它无法使用前缀缓存，每次调用都要重新发送。

RUN/CALL 内容仅在调用时注入，不会写入会话记录；只有通过 `agent.create_session()` 或 `agent.load_session()` 创建的会话会接入智能体的实时上下文源。

### 5. 编写 Skill

Skill 是 Markdown 文件，带 YAML frontmatter：

```markdown
<!-- .minimal_agent/skills/commit/SKILL.md -->
---
name: commit
description: 创建具有规范提交信息的 Git 提交。用户请求提交已暂存改动时使用。
---

# 创建提交

1. 执行 `git status` 和 `git diff --staged` 查看将要提交的内容。
2. 使用 conventional commits 风格编写提交信息，如 `feat:`、`fix:`、`refactor:`。
3. 标题保持在 72 个字符以内；需要上下文时添加正文。
4. 执行 `git commit -m "<message>"`，并报告提交 hash。
```

frontmatter 必填字段：

- `name`：1 至 64 个字符，只能含小写字母、数字和连字符；**必须与父目录名称一致**。
- `description`：1 至 1024 个字符。这是模型在技能列表中看到的文字，应足够具体以便模型决定何时调用。

可选字段 `license`、`compatibility`、`metadata`、`allowed-tools` 见 [官方规范](https://agentskills.io/specification)。

Skill 按以下优先级从两个根目录发现：

1. **项目级**：工作区根目录或任意祖先目录中的 `.minimal_agent/skills/<name>/SKILL.md`。
2. **用户级**：`~/.minimal_agent/skills/<name>/SKILL.md`，可用于所有项目。

同名项目级 Skill 会覆盖用户级 Skill（不区分大小写），但被覆盖的 Skill 仍会被记录，便于查看覆盖关系。

#### 启用 Skills

向 `Agent` 传入 `workspace_root` 后会自动启用：

```python
agent = Agent(
    llm=llm,
    tools=[...],
    workspace_root=Path.cwd(),
)
```

框架会在构造时扫描一次 Skill，注册内置 `skill` 工具，并将技能列表以 `<context name="availableSkills">` 注入系统提示词。传入 `enable_skills=False` 可禁用。

#### 模型如何使用 Skill

模型先读取系统提示词中的 Skill 列表；判断任务匹配后调用 `skill` 工具并传入技能名称。工具读取完整 `SKILL.md` 后作为工具结果返回，模型在该轮剩余步骤中遵循其中指令。Skill 可以引用同目录下的 `scripts/`、`references/`、`assets/`，提示词只需让模型用既有工具读取它们。

### 6. 管理上下文窗口

长对话最终会超过模型上下文窗口。`max_turns` 限制的是 LLM 调用次数，不是 token；真正的控制点是**投影**：Store 保存完整历史，`Context.project()` 决定每次调用实际发送给模型的视图。

例如，固定首条任务消息并保留最后 40 条：

```python
from minimal_agent import Agent, Context, Message


class WindowedContext(Context):
    def project(self) -> list[Message]:
        msgs = self._store.messages
        if len(msgs) <= 40:
            return msgs
        return msgs[:1] + msgs[-40:]


agent = Agent(
    llm=llm,
    tools=[...],
    workspace_root=workspace,
    context_cls=WindowedContext,
)
```

不要使用简单的 `msgs[-40:]`，它会丢失首条用户任务。`project()` 不得修改 Store；Store 是持久记录，投影只是视图。该方法会在每次 LLM 调用时执行，因此应保持轻量。

也可以重写 `Context.add()` 对消息进行脱敏，或重写异步 `assemble()` 执行 token 预算、向量检索、摘要和缓存等操作。上下文类属于智能体身份的一部分，创建和恢复会话时会校验其导入路径；更换类会触发 `SessionConfigMismatchError`，防止无声地扩大或截断历史。

#### 投影与审计记录

每次 LLM 调用都会记录发送的 Store 切片，因此 `reconstruct_call()` 可以重建精确输入并验证哈希。仅选择已有消息的窗口、过滤、预算、固定首条等投影可完整重建；合成新消息的投影（例如摘要或截断工具结果）无法诚实地表达为 Store 范围，记录会标记为 `projected: null`，`reconstruct_call()` 会报告不可重建的原因，而不会错误地返回看似有效的输入。

#### 恢复会话

上下文类会持久化到 `session.json`，恢复时与模型、后端一样校验。用普通 `Context` 加载 `WindowedContext` 会话会抛出 `SessionConfigMismatchError`；反过来也一样。这能避免意外向模型发送全部历史，或意外截断你以为仍然有效的消息。
