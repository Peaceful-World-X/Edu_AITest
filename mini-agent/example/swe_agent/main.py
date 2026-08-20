"""在浏览器中运行的软件工程师代理。

提供完整的读写、Shell 工具集，并支持创建子代理。运行方式：

    uv run main.py        # 浏览器访问：http://localhost:8000

配置通过 minimal_agent.settings 加载。
"""

from pathlib import Path

from minimal_agent.tools.builtin import (
    EditFile,
    Glob,
    Grep,
    ReadFile,
    RunShell,
    SpawnAgents,
    WebExtract,
    WebSearch,
    WriteFile,
)

from minimal_agent import LLM, Agent, App, settings

workspace = Path(__file__).resolve().parents[2]

llm = LLM(
    model=settings.LLM_MODEL,
    backend=settings.LLM_BACKEND,
    timeout=settings.OPENAI_TIMEOUT,
    max_retries=settings.OPENAI_MAX_RETRIES,
)

# 读、编辑、写入工具共用同一份读取时间记录，用于确认文件已被读取且之后未发生变化。
read_timestamps: dict[str, float] = {}

tools = [
    ReadFile(workspace_root=workspace, read_timestamps=read_timestamps),
    EditFile(workspace_root=workspace, read_timestamps=read_timestamps),
    WriteFile(workspace_root=workspace, read_timestamps=read_timestamps),
    RunShell(workspace_root=workspace),
    Grep(workspace_root=workspace),
    Glob(workspace_root=workspace),
    WebSearch(),
    WebExtract(),
]

# spawn_agents 会将任务分发给并发运行的子代理；每个子代理使用相同工具集，记录在当前会话下。
spawn_agents = SpawnAgents(
    llm=llm,
    available_tools={tool.name: tool for tool in tools},
    workspace_root=workspace,
)

agent = Agent(
    llm=llm,
    tools=[*tools, spawn_agents],
    workspace_root=workspace,
)

app = App(agents=agent)

if __name__ == "__main__":
    app.serve()
