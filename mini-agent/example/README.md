# 示例

这里提供两个可独立运行的起始示例。每个示例都只有一个 `main.py`：创建
`Agent`，交给 `App`，并通过同一个进程和端口提供 API 与内置聊天 Web UI。

| 示例 | 说明 |
|---|---|
| [swe_agent/](swe_agent/) | 软件工程师智能体：文件读取、写入、编辑、Shell、搜索、网页访问和子智能体 |
| [research_agent/](research_agent/) | 研究助手：网页搜索和只读文件访问，启用推理；存在 `.minimal_agent/mcp.json` 时加载其中的 MCP 服务器 |

## 快速开始

选择一个示例后执行：

```bash
cd swe_agent            # 或 research_agent
cp .env.example .env    # 编辑该文件并设置 API 密钥
uv sync
uv run main.py          # → http://localhost:8000
```

每个目录中的 README 都提供了更详细的说明。

## 基本结构

所有示例都遵循顶层 [README](../README.md) 中相同的三行核心代码：

```python
llm = LLM(model="gpt-4o-mini", backend="openai", api_key=os.environ["OPENAI_API_KEY"])
agent = Agent(llm=llm, tools=[...], workspace_root=Path.cwd())
app = App(agents=agent)
```

配置值直接从环境变量读取或写在代码中，没有额外的配置层。更换工具、模型或提示词，即可得到一个不同的智能体。
