"""在浏览器中运行的研究代理。

提供网络搜索和只读文件访问功能，不会写入文件或执行 Shell 命令。运行方式：

    uv run main.py        # 浏览器访问：http://localhost:8000

配置通过 minimal_agent.settings 加载。

启动时会连接 `.minimal_agent/mcp.json` 中声明的 MCP 服务器（标准 `mcpServers` 格式），并将其工具交给代理。
"""

import asyncio
from pathlib import Path

from minimal_agent.llm import ReasoningConfig
from minimal_agent.tools.builtin import (
    EditFile,
    Glob,
    Grep,
    ReadFile,
    WebExtract,
    WebSearch,
    WriteFile,
)
from minimal_agent.tools.mcp import MCPToolProvider

from minimal_agent import LLM, Agent, App, settings

workspace = Path(__file__).resolve().parents[2]
mcp_config = workspace / ".minimal_agent" / "mcp.json"

# 行为提示词定义代理的身份，这里是只读研究员。
# 使用相对当前文件的路径，确保从任意目录运行时都能找到它。
behavior = Path(__file__).parent / "behavior.md"

# 推理（“思考”）功能需要主动开启，并且与服务商有关：此处声明如何请求推理以及从何处接收推理过程。
# 这一写法适用于 OpenRouter，它会在 `reasoning` 字段返回推理过程。
# 若模型或后端不支持推理，请删除此处和下方的 `reasoning_config`。
reasoning = ReasoningConfig(response_field="reasoning")

llm = LLM(
    model=settings.LLM_MODEL,
    backend=settings.LLM_BACKEND,
    reasoning_config=reasoning,
    timeout=settings.OPENAI_TIMEOUT,
    max_retries=settings.OPENAI_MAX_RETRIES,
)


async def main():
    # from_json() 读取 .minimal_agent/mcp.json（例如 Notion 服务器配置）；文件缺失时会立即报错。
    # 文件中的 ${VAR} 会在加载时展开为环境变量。provider 持有 MCP 服务器连接，必须在代理整个生命周期内保持打开，
    # 因此在此代码块中创建并运行应用。使用异步 `a_serve()`，因为阻塞式 `app.serve()` 会尝试管理自己的事件循环。
    # 三个文件工具共用同一个字典：read_file 在这里记录已读文件，edit_file/write_file 用它实施“修改前必须先读取”的保护。
    # 若分别使用字典，读取记录不会共享，edit_file 将拒绝所有调用并提示“文件尚未读取”。
    read_timestamps: dict[str, float] = {}

    provider = (
        MCPToolProvider.from_json(mcp_config)
        if mcp_config.is_file()
        else MCPToolProvider([])
    )
    async with provider as mcp_tools:
        agent = Agent(
            llm=llm,
            tools=[
                ReadFile(workspace_root=workspace, read_timestamps=read_timestamps),
                Grep(workspace_root=workspace),
                Glob(workspace_root=workspace),
                WebSearch(),
                WebExtract(),
                EditFile(workspace_root=workspace, read_timestamps=read_timestamps),
                WriteFile(workspace_root=workspace, read_timestamps=read_timestamps),
                *mcp_tools,  # 例如来自 .minimal_agent/mcp.json 的 mcp__notionApi__*
            ],
            prompt=behavior,
            workspace_root=workspace,
        )
        app = App(agents=agent)
        await app.a_serve()


if __name__ == "__main__":
    asyncio.run(main())
