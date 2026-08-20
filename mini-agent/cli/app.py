"""负责创建智能体、选择会话并启动终端交互循环。"""

from pathlib import Path

import render
from minimal_agent.agent import SessionConfigMismatchError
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
from repl import run_loop

from minimal_agent import LLM, Agent, Session, SessionManager, settings


def _build_agent(workspace: Path) -> Agent:
    """使用全部内置工具创建默认智能体。"""
    llm = LLM(
        model=settings.LLM_MODEL,
        backend=settings.LLM_BACKEND,
        timeout=settings.OPENAI_TIMEOUT,
        max_retries=settings.OPENAI_MAX_RETRIES,
    )

    read_timestamps: dict[str, float] = {}

    builtin_tools = [
        ReadFile(
            workspace_root=workspace,
            read_timestamps=read_timestamps,
        ),
        EditFile(
            workspace_root=workspace,
            read_timestamps=read_timestamps,
        ),
        WriteFile(
            workspace_root=workspace,
            read_timestamps=read_timestamps,
        ),
        RunShell(workspace_root=workspace),
        Grep(workspace_root=workspace),
        Glob(workspace_root=workspace),
        WebSearch(),
        WebExtract(),
    ]

    # 子智能体通过工具名称查找实例，因此需要提前建立名称到工具的映射。
    tools_by_name = {t.name: t for t in builtin_tools}

    spawn_agents = SpawnAgents(
        llm=llm,
        available_tools=tools_by_name,
        workspace_root=workspace,
    )

    return Agent(
        llm=llm,
        tools=[*builtin_tools, spawn_agents],
        workspace_root=workspace,
        session_manager=SessionManager(base_dir=Path(settings.SESSIONS_DIR)),
    )


async def _pick_session(agent: Agent) -> Session | None:
    """让用户选择已有会话或创建新会话。

    会话统一通过智能体提供的方法创建和恢复，以确保系统提示词、模型配置
    和持久化工作区等智能体身份信息始终保持一致。
    """
    sessions = agent.session_manager.list_sessions()

    if not sessions:
        render.print_info("Starting new session.")
        return await agent.create_session()

    render.print_session_list(sessions)
    render.console.print()

    while True:
        try:
            choice = render.console.input(
                "[bold]Choose a session[/bold] [dim](number or 'n' for new)[/dim]: "
            )
        except (EOFError, KeyboardInterrupt):
            render.print_info("\nStarting new session.")
            return await agent.create_session()

        choice = choice.strip().lower()

        if choice in ("/exit", "/quit", "/q"):
            return None

        if choice == "n" or choice == "":
            return await agent.create_session()

        try:
            idx = int(choice) - 1
            if 0 <= idx < len(sessions[:10]):
                meta = sessions[idx]
                try:
                    return await agent.load_session(meta.session_id)
                except SessionConfigMismatchError as e:
                    render.print_error(str(e))
                    continue
        except ValueError:
            pass

        render.print_error("Invalid choice. Enter a number or 'n'.")


async def run() -> None:
    """初始化并运行终端客户端。"""
    workspace = Path.cwd()
    agent = _build_agent(workspace)

    render.print_header(
        model=settings.LLM_MODEL,
        backend=settings.LLM_BACKEND,
        workspace=str(workspace),
    )

    session = await _pick_session(agent)

    if session is None:
        render.print_info("Goodbye.")
        return

    render.print_info(f"Session: {session.session_id}")
    render.print_info("")

    await run_loop(agent, session)
