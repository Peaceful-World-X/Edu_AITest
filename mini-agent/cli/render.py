"""使用 Rich 渲染终端界面。"""

from minimal_agent.llm.types import Message, Role, Usage
from rich.console import Console
from rich.live import Live
from rich.markdown import Markdown
from rich.rule import Rule
from rich.text import Text

console = Console()


def print_header(model: str, backend: str, workspace: str) -> None:
    console.print()
    console.print("[bold green]minimal-agent[/bold green]")
    console.print(f"[dim]{model} · {backend}[/dim]")
    console.print(f"[dim]{workspace}[/dim]")
    console.print("[dim]/help for commands · Ctrl+D to exit[/dim]")
    console.print(Rule(style="dim"))


def print_user(content: str) -> None:
    console.print(f"[bold cyan]> {content}[/bold cyan]")
    console.print()


def print_assistant(content: str) -> None:
    md = Markdown(content)
    console.print(md)
    console.print()


def print_tool_call(name: str, arguments: dict) -> None:
    # 工具名称和参数压缩为一行，并使用弱化颜色显示。
    args_str = ", ".join(f"{k}={v!r}" for k, v in arguments.items())
    console.print(f"  [dim]▶ {name}({args_str})[/dim]")


def print_tool_result(content: str | None) -> None:
    if not content:
        return
    # 工具结果只显示最多 200 个字符的弱化预览，避免占满终端。
    preview = content[:200]
    if len(content) > 200:
        preview += "…"
    console.print(f"  [dim]  ↳ {preview}[/dim]")


def print_message(msg: Message) -> None:
    """渲染 agent.run() 返回的一条非流式消息。"""
    if msg.role == Role.ASSISTANT:
        if msg.tool_calls:
            for tc in msg.tool_calls:
                print_tool_call(tc.name, tc.arguments)
        if msg.content:
            print_assistant(msg.content)
    elif msg.role == Role.TOOL:
        print_tool_result(msg.content if isinstance(msg.content, str) else None)


class AssistantStream:
    """实时显示助手的流式文本，并在结束后重新渲染为 Markdown。

    文本片段到达时直接显示在 `rich.Live` 区域，不逐片段解析 Markdown，
    从而避免界面闪烁。调用 `finish()` 后会清除动态区域，并将完整内容
    统一解析为 Markdown 后重新输出。

    使用方法：
        stream = AssistantStream()
        stream.add(chunk_text)   # 每收到一个流式片段时调用
        stream.finish()          # 助手消息正式写入会话后调用
    """

    def __init__(self) -> None:
        self._text = ""
        # transient=True 会在停止动态区域时清除原始文本，为最终渲染腾出位置。
        self._live = Live(console=console, transient=True, auto_refresh=False)
        self._started = False

    @property
    def started(self) -> bool:
        return self._started

    def add(self, delta: str) -> None:
        if not delta:
            return
        if not self._started:
            self._live.start()
            self._started = True
        self._text += delta
        self._live.update(Text(self._text), refresh=True)

    def finish(self) -> None:
        """关闭动态区域，并将完整文本作为 Markdown 重新输出。

        此方法可重复调用：首次输出后会清空缓冲区，后续调用不会重复输出。
        """
        if self._started:
            self._live.stop()
            self._started = False
        if self._text:
            print_assistant(self._text)
            self._text = ""


def print_usage(usage: Usage | None) -> None:
    if usage is None:
        console.print("[dim]No usage data yet.[/dim]")
        return
    console.print(
        f"[dim]Tokens — "
        f"prompt: {usage.prompt_tokens:,}  "
        f"completion: {usage.completion_tokens:,}  "
        f"total: {usage.total_tokens:,}[/dim]"
    )


def print_session_list(
    sessions: list, current_id: str | None = None
) -> None:
    if not sessions:
        console.print("[dim]No sessions found.[/dim]")
        return

    for i, meta in enumerate(sessions[:10], 1):
        marker = " ←" if meta.session_id == current_id else ""
        tokens = f"{meta.usage.total_tokens:,} tokens" if meta.usage else "no usage"
        console.print(
            f"  [bold][{i}][/bold] {meta.session_id}  "
            f"[dim]({tokens}){marker}[/dim]"
        )
    console.print("  [bold]\\[n][/bold] New session")


def print_error(msg: str) -> None:
    console.print(f"[red]{msg}[/red]")


def print_info(msg: str) -> None:
    console.print(f"[dim]{msg}[/dim]")


def prompt_permission(tool_name: str, description: str) -> bool:
    """询问用户是否允许执行工具；允许时返回 True。"""
    console.print(f"  [bold yellow]⚠ {description}[/bold yellow]")
    try:
        choice = console.input("  [bold]Allow? [y/N][/bold] ").strip().lower()
    except (EOFError, KeyboardInterrupt):
        return False
    return choice in ("y", "yes")
