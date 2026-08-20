# Minimal Agent 文件树

`minimal_agent/` 是 Mini-Agent 的核心 Python 框架。下面按实际目录层级介绍工程文件；自动生成的 `.venv`、缓存和构建产物未列出，测试目录中仅用于包标记的空 `__init__.py` 也予以省略。

```text
minimal_agent/
├── .claude/                                  # 项目内置的示例 Skills
│   └── skills/
│       ├── code-review/SKILL.md               # 代码审查技能及输出规范
│       └── explain/SKILL.md                   # 代码结构讲解技能
│
├── src/minimal_agent/                         # 可安装、可发布的核心源码包
│   ├── __init__.py                            # 公共 API：Agent、LLM、Session、App 等
│   ├── config.py                              # 模型后端、密钥、.env 和会话目录配置
│   ├── events.py                              # 运行、调用、工具和子智能体事件模型
│   ├── audit.py                               # 会话审计、调用重建和运行记录查询
│   │
│   ├── agent/                                 # Agent 循环、上下文与会话系统
│   │   ├── __init__.py                        # Agent 子包公共导出
│   │   ├── agent.py                           # 决策、工具调用、观察和流式响应主循环
│   │   ├── context.py                         # 系统提示词、消息和动态上下文组装
│   │   ├── message_store.py                   # 消息追加、JSONL 持久化与恢复
│   │   ├── scope.py                           # 根 Agent 与子 Agent 的执行记录作用域
│   │   ├── session.py                         # 会话创建、恢复、列表和元数据管理
│   │   ├── sinks.py                           # 事件、调用、运行和 Blob 的磁盘写入
│   │   ├── view.py                            # 提供给工具使用的只读会话视图
│   │   └── defaults/
│   │       └── behavior.md                    # 默认软件工程 Agent 行为提示词
│   │
│   ├── context_sources/                       # 注入模型的动态环境信息
│   │   ├── __init__.py                        # 上下文源公共导出
│   │   ├── base.py                            # 上下文源协议和 SESSION/RUN/CALL 放置规则
│   │   ├── agents_md.py                       # 发现并加载工作区 AGENTS.md
│   │   ├── directory_tree.py                  # 收集工作区目录树
│   │   ├── git_status.py                      # 收集 Git 工作区状态
│   │   ├── skills.py                          # 将 Skills 索引注入模型上下文
│   │   └── workspace_source.py                # 注入规范化的工作区根路径
│   │
│   ├── llm/                                   # OpenAI 兼容模型访问层
│   │   ├── __init__.py                        # LLM 类型和客户端公共导出
│   │   ├── llm.py                             # 请求构造、响应解析、流式输出和工具调用
│   │   └── types.py                           # 消息、用量、推理和工具调用数据模型
│   │
│   ├── skills/                                # Agent Skills 发现系统
│   │   ├── __init__.py                        # Skills 公共导出
│   │   ├── discovery.py                       # 扫描、解析和校验 SKILL.md
│   │   └── errors.py                          # Skills 格式及发现异常
│   │
│   ├── tools/                                 # 工具基础设施与内置工具
│   │   ├── __init__.py                        # 工具公共 API
│   │   ├── base.py                            # BaseTool、输入校验和权限契约
│   │   ├── context.py                         # 工具执行上下文与权限回调
│   │   ├── dispatcher.py                      # 工具查找、校验、授权、执行和事件记录
│   │   ├── results.py                         # 文本、图片等标准工具结果
│   │   │
│   │   ├── mcp/                               # MCP 外部工具接入
│   │   │   ├── __init__.py                    # MCP 公共导出及可选依赖提示
│   │   │   ├── adapter.py                     # MCP 工具到 BaseTool 的适配器
│   │   │   ├── config.py                      # stdio、HTTP 服务器配置
│   │   │   ├── loader.py                      # 解析 .minimal_agent/mcp.json
│   │   │   └── provider.py                    # 连接服务器、发现工具和管理生命周期
│   │   │
│   │   └── builtin/                           # 框架自带工具
│   │       ├── __init__.py                    # 所有内置工具的统一导出
│   │       ├── _filesystem/
│   │       │   ├── __init__.py
│   │       │   └── helpers.py                 # 路径边界、排序和截断公共逻辑
│   │       ├── _tavily/
│   │       │   ├── __init__.py
│   │       │   └── client.py                  # Tavily 搜索与提取 API 客户端
│   │       ├── edit_file/
│   │       │   ├── __init__.py
│   │       │   ├── schema.py                  # 精确文本替换输入模型
│   │       │   ├── helpers.py                 # 唯一匹配、替换和差异预览
│   │       │   └── tool.py                    # 安全编辑文件工具
│   │       ├── glob/
│   │       │   ├── __init__.py
│   │       │   ├── schema.py                  # 文件通配参数
│   │       │   └── tool.py                    # 工作区文件匹配工具
│   │       ├── grep/
│   │       │   ├── __init__.py
│   │       │   ├── schema.py                  # 内容搜索参数
│   │       │   ├── helpers.py                 # ripgrep 参数、排序和截断
│   │       │   └── tool.py                    # 工作区内容搜索工具
│   │       ├── read_file/
│   │       │   ├── __init__.py
│   │       │   ├── schema.py                  # 路径、偏移和行数参数
│   │       │   ├── helpers.py                 # 文本、图片和 PDF 读取
│   │       │   └── tool.py                    # 文件读取及读取时间记录
│   │       ├── write_file/
│   │       │   ├── __init__.py
│   │       │   ├── schema.py                  # 目标路径和完整内容参数
│   │       │   ├── helpers.py                 # UTF-8 写入和目录创建
│   │       │   └── tool.py                    # 新建或覆盖文件工具
│   │       ├── run_shell/
│   │       │   ├── __init__.py
│   │       │   ├── schema.py                  # 命令和超时参数
│   │       │   ├── helpers.py                 # 命令拆分、安全性及路径检查
│   │       │   ├── shell.py                   # 持久化 Shell 进程管理
│   │       │   └── tool.py                    # Shell 命令执行工具
│   │       ├── skill/
│   │       │   ├── __init__.py
│   │       │   ├── schema.py                  # 技能名称输入模型
│   │       │   └── tool.py                    # 按需读取完整 SKILL.md
│   │       ├── spawn_agents/
│   │       │   ├── __init__.py
│   │       │   ├── schema.py                  # 子任务、工具和轮次参数
│   │       │   ├── sub_agent.md               # 子智能体行为提示词
│   │       │   └── tool.py                    # 并发运行并汇总多个子智能体
│   │       ├── web_search/
│   │       │   ├── __init__.py
│   │       │   ├── schema.py                  # 搜索词、数量和时间范围参数
│   │       │   └── tool.py                    # Tavily 网页搜索工具
│   │       └── web_extract/
│   │           ├── __init__.py
│   │           ├── schema.py                  # URL、查询和提取深度参数
│   │           └── tool.py                    # Tavily 网页正文提取工具
│   │
│   └── server/                                # FastAPI 服务端
│       ├── __init__.py                        # 导出 App
│       ├── app.py                             # 注册 Agent、API 和 Web 静态页面
│       ├── deps.py                            # FastAPI 依赖注入
│       ├── schemas.py                         # HTTP 请求与响应模型
│       ├── service.py                         # 会话和消息转换等共享业务逻辑
│       └── routes/
│           ├── __init__.py                    # 汇总 /api 路由
│           ├── agents.py                      # Agent 列表接口
│           ├── chat.py                        # SSE 流式聊天接口
│           ├── config.py                      # 前端运行配置接口
│           ├── observability.py               # 运行和调用记录查询接口
│           ├── sessions.py                    # 会话创建、读取和分支接口
│           └── tools.py                       # 工具元数据接口
│
├── tests/                                     # pytest 自动化测试
│   ├── conftest.py                            # 全局共享测试夹具
│   ├── test_audit.py                          # 审计和运行记录重建
│   ├── test_config.py                         # .env 发现与 Agnes 配置
│   ├── test_context_sources.py                # 内置上下文源
│   ├── test_events.py                         # 事件模型和分发
│   ├── test_public_api.py                     # 顶层公共 API
│   ├── test_server_app.py                     # FastAPI 应用和聊天接口
│   ├── test_server_observability.py           # 服务端可观测性接口
│   ├── agent/
│   │   ├── test_agent.py                      # Agent 主循环和流式执行
│   │   ├── test_agent_skills.py               # Agent 与 Skills 集成
│   │   ├── test_context.py                    # 上下文组装和运行边界
│   │   ├── test_message_store.py              # 消息持久化和修复
│   │   ├── test_scope.py                      # 父子执行作用域
│   │   ├── test_session.py                    # 会话创建与恢复
│   │   ├── test_sinks.py                      # 记录写入和 Blob 去重
│   │   └── test_view.py                       # 只读会话视图
│   ├── llm/
│   │   ├── test_reasoning.py                  # 推理参数及响应
│   │   ├── test_request_building.py           # 模型请求构造
│   │   ├── test_response_parsing.py           # 模型响应解析
│   │   ├── test_stream.py                     # 流式响应
│   │   ├── test_stream_accumulator.py         # 流式内容和工具参数累加
│   │   └── test_tool_from_model.py             # Pydantic 到工具 Schema 转换
│   ├── skills/
│   │   └── test_discovery.py                  # Skills 扫描、校验和覆盖规则
│   └── tools/
│       ├── test_dispatcher.py                 # 工具调度、权限和异常处理
│       ├── mcp/
│       │   ├── test_adapter.py                # MCP 工具适配
│       │   ├── test_loader.py                 # MCP JSON 配置加载
│       │   └── test_provider.py               # MCP 连接和生命周期
│       └── builtin/
│           ├── test_skill_tool.py             # SkillTool
│           ├── _filesystem/test_helpers.py    # 文件系统公共安全逻辑
│           ├── edit_file/                     # 编辑工具及辅助逻辑测试
│           ├── glob/                          # 文件匹配工具测试
│           ├── grep/                          # 内容搜索工具测试
│           ├── read_file/                     # 文本、图片、PDF 读取测试
│           ├── write_file/                    # 文件写入测试
│           ├── run_shell/                     # Shell 工具和持久进程测试
│           ├── spawn_agents/                  # 子智能体工具测试
│           ├── web_search/                    # 网页搜索工具测试
│           └── web_extract/                   # 网页提取工具测试
│
├── .python-version                            # uv 使用的默认 Python 版本
├── pyproject.toml                             # 包元数据、依赖、Ruff 和 pytest 配置
├── uv.lock                                    # 精确依赖版本锁文件
├── Makefile                                   # format、lint、test 等开发命令
├── README.md                                  # 核心框架使用文档
├── CLAUDE.md                                  # 架构约束和智能体开发指南
├── FILES.md                                   # 当前文件树说明
└── LICENSE                                    # MIT 许可证
```

## 阅读顺序

第一次阅读源码时，建议依次查看：

```text
src/minimal_agent/__init__.py
    → agent/agent.py
    → agent/context.py
    → llm/llm.py
    → tools/dispatcher.py
    → tools/builtin/
    → server/app.py
```

这条路径依次对应公共入口、Agent 主循环、上下文组装、模型调用、工具执行和 Web 服务。
