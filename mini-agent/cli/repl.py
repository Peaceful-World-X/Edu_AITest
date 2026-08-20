"""终端交互循环：接收输入、运行智能体并渲染结果。"""

import render
from minimal_agent.agent import Agent, Session
from minimal_agent.llm.types import Message, Role, StreamChunk
from prompt_toolkit import PromptSession
from prompt_toolkit.formatted_text import HTML
from prompt_toolkit.key_binding import KeyBindings
from rich.console import Console
from rich.live import Live
from rich.spinner import Spinner

console = Console()


def _build_prompt_session() -> PromptSession:
    """创建支持多行输入的 prompt_toolkit 会话。

    Enter 提交内容，Alt+Enter 插入换行。
    """
    bindings = KeyBindings()

    @bindings.add("escape", "enter")
    def _newline(event):
        event.current_buffer.insert_text("\n")

    return PromptSession(
        key_bindings=bindings,
        multiline=False,  # 默认使用 Enter 提交内容
    )


async def run_loop(agent: Agent, session: Session) -> None:
    """持续接收用户输入并运行智能体，直到用户退出。"""
    prompt_session = _build_prompt_session()

    while True:
        try:
            user_input = await prompt_session.prompt_async(
                HTML("<ansigreen><b>&gt; </b></ansigreen>"),
            )
        except (EOFError, KeyboardInterrupt):
            render.print_info("\nGoodbye.")
            return

        user_input = user_input.strip()
        if not user_input:
            continue

        # 斜杠开头的内容由客户端直接处理，不发送给大模型。
        if user_input.startswith("/"):
            should_continue = _handle_command(user_input, session)
            if not should_continue:
                return
            continue

        # 普通输入先写入会话上下文，再交给智能体处理。
        session.context.add(Message(role=Role.USER, content=user_input))

        try:
            spinner = Live(
                Spinner("dots", text="[dim]Thinking…[/dim]"),
                console=console,
                transient=True,
            )
            spinner.start()
            stream = render.AssistantStream()

            def _make_permission_callback(active_spinner: Live):
                async def _ask(tool_name: str, description: str) -> bool:
                    """暂停动态输出，请求工具权限后恢复原来的显示状态。"""
                    was_spinning = active_spinner.is_started
                    if was_spinning:
                        active_spinner.stop()
                    allowed = render.prompt_permission(tool_name, description)
                    if was_spinning:
                        active_spinner.start()
                    return allowed

                return _ask

            _ask_permission = _make_permission_callback(spinner)

            # 会话会自动订阅作用域中的用量统计，无需额外注册统计回调。
            async for item in agent.run(
                session.context,
                stream=True,
                permission_callback=_ask_permission,
            ):
                if isinstance(item, StreamChunk):
                    # 收到首个文本片段后，停止思考动画并切换到流式文本区域。
                    if item.text and spinner.is_started:
                        spinner.stop()
                    stream.add(item.text)
                    continue

                # 非流式片段表示一条已经正式写入会话的消息。
                if item.role == Role.ASSISTANT:
                    # 将流式原始文本重新渲染为 Markdown，再显示完整工具调用。
                    stream.finish()
                    if item.tool_calls:
                        for tc in item.tool_calls:
                            render.print_tool_call(tc.name, tc.arguments)
                elif item.role == Role.TOOL:
                    render.print_message(item)
                    # 工具执行完成后重新显示动画，等待下一次模型响应。
                    spinner.start()

            if spinner.is_started:
                spinner.stop()
            stream.finish()

        except KeyboardInterrupt:
            render.print_info("\n[interrupted]")
            if spinner.is_started:
                spinner.stop()
            stream.finish()
            continue


def _handle_command(command: str, session: Session) -> bool:
    """处理斜杠命令；需要退出交互循环时返回 False。"""
    cmd = command.lower().split()[0]

    if cmd in ("/exit", "/quit", "/q"):
        render.print_info("Goodbye.")
        return False

    elif cmd == "/usage":
        render.print_usage(session.usage)

    elif cmd == "/session":
        render.print_info(f"Session: {session.session_id}")
        render.print_info(f"Created: {session.created_at}")
        render.print_usage(session.usage)

    elif cmd == "/help":
        render.print_info("Commands:")
        render.print_info("  /help     — show this message")
        render.print_info("  /usage    — show token usage")
        render.print_info("  /session  — show session info")
        render.print_info("  /exit     — exit the REPL")
        render.print_info("")
        render.print_info("Alt+Enter for multiline input.")

    else:
        render.print_error(f"Unknown command: {cmd}")

    return True
