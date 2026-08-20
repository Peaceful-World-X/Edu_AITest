# 研究助手

这是一个在浏览器中运行的研究智能体：提供网页搜索和只读文件访问，不允许写文件或执行 Shell 命令。行为提示词 [behavior.md](behavior.md) 引导它查找、交叉验证并引用信息来源。它还启用了模型的**推理**（"思考"）能力，推理过程会作为可折叠内容流式显示在聊天界面中。完整实现位于 [main.py](main.py)。

它也可以连接 **MCP 服务器**：在 mini-agent 仓库中创建 `.minimal_agent/mcp.json`，并采用 MCP 市场使用的标准 `mcpServers` 格式。启动时会发现其中的工具，并以 `mcp__<server>__<tool>` 名称交给智能体。MCP 是可选的，没有此文件时研究助手只使用内置工具。例如，为研究助手添加 Notion 访问能力：

```json
{
  "mcpServers": {
    "notionApi": {
      "command": "npx",
      "args": ["-y", "@notionhq/notion-mcp-server"],
      "env": { "NOTION_TOKEN": "${NOTION_SECRET}" }
    }
  }
}
```

加载时会从环境变量或 `.env` 展开 `${VAR}` 引用。若变量未设置，程序会立即启动失败，因此令牌不会写入该文件。

## 运行

```bash
cp .env.example .env    # 编辑该文件，设置 OPENROUTER_API_KEY（以及 TAVILY_API_KEY）
uv sync
uv run main.py
```

打开 http://localhost:8000。API 文档位于 `/docs`，接口位于 `/api`。

> `uv sync` 会从相邻的 `../../minimal_agent` 源码目录以可编辑模式安装 `mini-agent-kit`。从源码检出运行时，还需要在仓库根目录执行一次 `make ui` 构建 UI（需要 Node）；发行版 wheel 已内置构建结果。也可以安装 PyPI 发行版：`pip install "mini-agent-kit[server]"`。

## 推理

推理是可选且与提供商相关的，因此需要在 [main.py](main.py) 中声明约定：

```python
reasoning = ReasoningConfig(response_field="reasoning")
```

`response_field` 指定返回推理轨迹的字段：OpenRouter 为 `"reasoning"`，Qwen/DeepSeek 为 `"reasoning_content"`。如果模型或后端不支持推理，删除 `ReasoningConfig` 以及 `LLM(...)` 调用中的 `reasoning_config=` 即可。

## 它本质上就是 FastAPI

`App` 继承自 `FastAPI`，可照常添加路由和中间件。与 swe_agent 示例的区别是：应用在 `MCPToolProvider` 的 `async with` 块**内部**创建并启动，因为该提供者拥有 MCP 服务器连接，必须在智能体整个生命周期内保持开启。因此 [main.py](main.py) 使用异步 `await app.a_serve()`，而不是阻塞式 `app.serve()`（后者会尝试管理自己的事件循环）；同样不能使用 `uvicorn main:app --reload`，因为这里没有可供 uvicorn 指向的模块级 `app`。
