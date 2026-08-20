# 软件工程师智能体

这是一个在浏览器中运行的软件工程师智能体：支持文件读取、写入、编辑、Shell 命令、
搜索、网页访问和创建子智能体，提供完整工具集。完整实现位于 [main.py](main.py)。

## 运行

```bash
cp .env.example .env    # 编辑该文件，设置 OPENAI_API_KEY（以及 TAVILY_API_KEY）
uv sync
uv run main.py
```

打开 http://localhost:8000。API 文档位于 `/docs`，接口位于 `/api`。

> `uv sync` 会从相邻的 `../../minimal_agent` 源码目录以可编辑模式安装 `mini-agent-kit`。从源码检出运行时，还需要在仓库根目录执行一次 `make ui` 构建 UI（需要 Node）；发行版 wheel 已内置构建结果。也可以安装 PyPI 发行版：`pip install "mini-agent-kit[server]"`。

## 它本质上就是 FastAPI

`App` 继承自 `FastAPI`，因此可以照常添加路由、中间件或传入 `lifespan`。也可直接使用 uvicorn 获取热重载（`serve()` 无法提供热重载）：

```bash
uvicorn main:app --reload
```
