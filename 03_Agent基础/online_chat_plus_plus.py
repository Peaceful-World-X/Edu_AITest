"""OpenAI Tools 调用教学示例。

大模型不会直接读取文件或执行代码，它只会生成结构化的 tool_calls。
Python 程序收到 tool_calls 后，负责执行真实函数，再把结果交还给模型。

本例默认通过 OpenAI SDK 调用 Agnes 的 OpenAI 兼容接口，模型使用
agnes-2.5-flash；API 密钥只从项目根目录的 .env 读取。

完整调用链路：
1. 程序把 TOOLS 工具说明和 messages 一起发给模型。
2. 模型判断是否需要工具，并返回工具名称和 JSON 参数。
3. 程序执行 read_file、write_file、run_python_script 或 get_weather。
4. 程序用 role=tool 和 tool_call_id 把执行结果返回模型。
5. 模型读取工具结果，继续调用工具或生成最终回答。
"""

# ============================================================
# 1. 声明并实现 Tools
# ============================================================
import json
import logging
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import httpx
from dotenv import load_dotenv
from openai import OpenAI, OpenAIError
from openai.types.chat import (
    ChatCompletionMessageParam,
    ChatCompletionToolParam,
)

GREEN = "\033[32m"
YELLOW = "\033[33m"
RESET = "\033[0m"

DEFAULT_BASE_URL = "https://apihub.agnes-ai.com/v1"
DEFAULT_MODEL = "agnes-2.5-flash"
LOGGER_NAME = "online_chat_plus.session"
MAX_TOOL_ROUNDS = 8
MAX_FILE_BYTES = 256 * 1024
MAX_RESULT_CHARS = 30_000
MAX_DISPLAY_CHARS = 2_000
DEFAULT_TIMEOUT_SECONDS = 30
WEATHER_API_TIMEOUT_SECONDS = 10

# Open-Meteo 使用 WMO 天气代码；转换成中文后再返回给模型。
WEATHER_CODE_DESCRIPTIONS = {
    0: "晴",
    1: "大部晴朗",
    2: "局部多云",
    3: "阴",
    45: "雾",
    48: "雾凇",
    51: "小毛毛雨",
    53: "中等毛毛雨",
    55: "强毛毛雨",
    56: "轻微冻毛毛雨",
    57: "强冻毛毛雨",
    61: "小雨",
    63: "中雨",
    65: "大雨",
    66: "轻微冻雨",
    67: "强冻雨",
    71: "小雪",
    73: "中雪",
    75: "大雪",
    77: "米雪",
    80: "小阵雨",
    81: "中等阵雨",
    82: "强阵雨",
    85: "小阵雪",
    86: "强阵雪",
    95: "雷暴",
    96: "雷暴伴小冰雹",
    99: "雷暴伴强冰雹",
}

# Tools 可以操作本地资源，因此必须先划定工作区和安全边界。
# 当前文件位于 03_Agent基础，SCRIPT_DIR 是日志输出目录，WORKSPACE_ROOT
# 是项目根目录。所有文件操作都限制在工作区内，防止模型使用 ../ 越界。
SCRIPT_DIR = Path(__file__).resolve().parent
WORKSPACE_ROOT = SCRIPT_DIR.parent
PROTECTED_DIRECTORIES = {".git", ".venv"}

# 记录文件最后一次被 read_file 读取时的修改时间。
# 与 mini-agent 一样，覆盖已有文件前必须先读，避免模型基于旧内容误写。
READ_VERSIONS: dict[Path, int] = {}


# 统一重定向和传统 Windows 终端的编码，避免工具结果包含中文时报错。
def configure_terminal_encoding() -> None:
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure:
            reconfigure(encoding="utf-8", errors="replace")


configure_terminal_encoding()


# 把 Python 对象转换成便于阅读的缩进 JSON。OpenAI SDK 返回的是 Pydantic
# 对象，需要先调用 model_dump 才能序列化。
def json_for_log(value: Any) -> str:
    def json_default(item: Any) -> Any:
        model_dump = getattr(item, "model_dump", None)
        if model_dump:
            return model_dump(exclude_none=True)
        return str(item)

    return json.dumps(
        value,
        ensure_ascii=False,
        indent=2,
        default=json_default,
    )


# 将模型生成的 JSON 参数转换成分字段文本。content、stdout 等多行字符串
# 直接按原格式展示，避免在单行 JSON 中出现大量 \n 转义符。
def format_payload(value: Any) -> str:
    if isinstance(value, str):
        try:
            value = json.loads(value)
        except json.JSONDecodeError:
            return value

    if not isinstance(value, dict):
        return json_for_log(value)

    sections: list[str] = []
    for key, item in value.items():
        if isinstance(item, str):
            rendered = item
        else:
            rendered = json_for_log(item)
        sections.append(f"{key}:\n{rendered}")
    return "\n\n".join(sections)


# 按角色展开 messages，使 system、user、assistant 和 tool 消息可以从上到下阅读。
def format_messages(messages: list[ChatCompletionMessageParam]) -> str:
    sections: list[str] = []
    for index, message in enumerate(messages, start=1):
        role = str(message.get("role", "unknown")).upper()
        parts = [f"[{index}] {role}"]

        content = message.get("content")
        if content is not None:
            if role == "TOOL":
                parts.append(format_payload(content))
            else:
                parts.append(
                    content if isinstance(content, str) else json_for_log(content)
                )

        tool_call_id = message.get("tool_call_id")
        if tool_call_id:
            parts.append(f"tool_call_id: {tool_call_id}")

        for tool_call in message.get("tool_calls") or []:
            function = tool_call.get("function", {})
            parts.append(
                "\n".join(
                    [
                        "[TOOL CALL]",
                        f"id: {tool_call.get('id', '')}",
                        f"name: {function.get('name', '')}",
                        "arguments:",
                        format_payload(function.get("arguments", "{}")),
                    ]
                )
            )

        sections.append("\n".join(parts))
    return "\n\n".join(sections)


# 一个阶段只写一个日志块，标题便于搜索，正文保留自然换行。
def log_block(logger: logging.Logger, title: str, content: str = "") -> None:
    separator = "=" * 80
    body = f"{separator}\n{title}"
    if content:
        body += f"\n{'-' * 80}\n{content}"
    logger.info("%s", body)


# 每次启动程序都创建一个新的日志文件，直接放在当前教学脚本同目录下。
# 文件名带微秒，避免快速连续启动时覆盖前一次日志。
def create_session_logger() -> tuple[logging.Logger, Path]:
    timestamp = datetime.now(timezone.utc).astimezone().strftime("%Y%m%d_%H%M%S_%f")
    log_path = SCRIPT_DIR / f"online_chat_plus_{timestamp}.log"

    logger = logging.getLogger(LOGGER_NAME)
    logger.setLevel(logging.DEBUG)
    logger.propagate = False

    # 测试或重复调用 main 时先关闭旧 Handler，避免一条事件被重复写入。
    for handler in logger.handlers[:]:
        handler.close()
        logger.removeHandler(handler)

    file_handler = logging.FileHandler(log_path, encoding="utf-8")
    file_handler.setFormatter(
        logging.Formatter(
            "%(asctime)s | %(levelname)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
    )
    logger.addHandler(file_handler)
    return logger, log_path


# 主程序结束时刷新并关闭文件，确保最后一条完整历史已经写入磁盘。
def close_session_logger(logger: logging.Logger) -> None:
    for handler in logger.handlers[:]:
        handler.flush()
        handler.close()
        logger.removeHandler(handler)


# 1.1 定义模型能看到的工具说明
#
# TOOLS 是工具的“说明书”，不是工具本身。每个工具包含：
# - name：工具唯一名称，必须与后面的 TOOL_FUNCTIONS 键一致。
# - description：告诉模型什么情况下应该使用这个工具。
# - parameters：用 JSON Schema 约束模型应该生成哪些参数。
#
# required 表示必填参数；additionalProperties=False 禁止模型随意添加参数。
# 模型阅读这些信息后，只负责生成 tool_calls，不会直接执行下面的函数。
TOOLS: list[ChatCompletionToolParam] = [
    # 工具一：读取文件，只需要 file_path。
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "读取项目工作区内的 UTF-8 文本文件。路径可使用相对于项目根目录的路径。",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "文件路径，例如 03_Agent基础/demo.py。",
                    }
                },
                "required": ["file_path"],
                "additionalProperties": False,
            },
        },
    },
    # 工具二：写入文件，需要 file_path 和完整的 content。
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": (
                "在项目工作区内创建或覆盖 UTF-8 文本文件。"
                "如果文件已经存在，必须先调用 read_file。"
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "文件路径，例如 03_Agent基础/demo.py。",
                    },
                    "content": {
                        "type": "string",
                        "description": "需要写入文件的完整内容。",
                    },
                },
                "required": ["file_path", "content"],
                "additionalProperties": False,
            },
        },
    },
    # 工具三：执行 Python 脚本，可携带参数和超时时间。
    {
        "type": "function",
        "function": {
            "name": "run_python_script",
            "description": (
                "使用当前 Python 解释器执行项目工作区内的 .py 脚本，"
                "并返回退出码、标准输出和错误输出。"
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "script_path": {
                        "type": "string",
                        "description": "Python 脚本路径，例如 03_Agent基础/demo.py。",
                    },
                    "arguments": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "传给脚本的命令行参数；不需要参数时传空数组。",
                    },
                    "timeout_seconds": {
                        "type": "integer",
                        "minimum": 1,
                        "maximum": 120,
                        "description": "超时时间，单位为秒，默认 30 秒。",
                    },
                },
                "required": ["script_path", "arguments"],
                "additionalProperties": False,
            },
        },
    },
    # 工具四：查询城市当前天气，只需要 city，不需要额外 API Key。
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": (
                "查询指定城市的当前天气，包括天气现象、温度、体感温度、"
                "湿度、降水量和风速。城市名称可以使用中文或英文。"
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "城市名称，例如北京、上海或 Shenzhen。",
                    }
                },
                "required": ["city"],
                "additionalProperties": False,
            },
        },
    },
]


# 1.2 实现真正执行任务的 Python 函数
#
# 下面四个函数才是真正执行任务的工具。工具说明中的参数名必须和
# 函数形参保持一致，dispatch_tool 才能通过 **arguments 正确调用。


# 所有文件工具先经过同一个路径检查，阻止访问工作区外或敏感目录。
def resolve_workspace_path(file_path: str) -> Path:
    raw_path = Path(file_path)
    resolved = (
        raw_path.resolve()
        if raw_path.is_absolute()
        else (WORKSPACE_ROOT / raw_path).resolve()
    )

    try:
        relative_path = resolved.relative_to(WORKSPACE_ROOT)
    except ValueError as error:
        raise ValueError(f"路径超出项目工作区：{file_path}") from error

    if any(
        part.lower() in PROTECTED_DIRECTORIES or part.lower().startswith(".env")
        for part in relative_path.parts
    ):
        raise ValueError(f"禁止访问敏感路径：{file_path}")

    return resolved


# 工具结果最终还要发回模型，因此需要限制长度，避免占满上下文窗口。
def truncate_text(text: str, max_chars: int = MAX_RESULT_CHARS) -> str:
    if len(text) <= max_chars:
        return text
    half = max_chars // 2
    return f"{text[:half]}\n\n... 中间内容已截断 ...\n\n{text[-half:]}"


# 读取是只读操作；写文件和执行脚本会改变本地状态，必须由用户确认。
# 这说明“模型请求调用工具”不等于“程序必须无条件执行工具”。
def confirm_action(description: str) -> bool:
    answer = input(f"{YELLOW}[需要确认] {description} [y/N]：{RESET}").strip()
    approved = answer.lower() in {"y", "yes"}

    # 工具确认也是用户输入的一部分，因此同样记录原始回答和最终判断。
    logger = logging.getLogger(LOGGER_NAME)
    if logger.handlers:
        log_block(
            logger,
            "USER TOOL CONFIRMATION",
            "\n".join(
                [
                    f"操作: {description}",
                    f"输入: {answer}",
                    f"是否允许: {approved}",
                ]
            ),
        )

    return approved


# read_file：读取 UTF-8 文本，并记录文件版本供 write_file 检查。
def read_file(file_path: str) -> dict[str, Any]:
    path = resolve_workspace_path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"文件不存在：{file_path}")
    if not path.is_file():
        raise ValueError(f"路径不是文件：{file_path}")
    if path.stat().st_size > MAX_FILE_BYTES:
        raise ValueError(
            f"文件过大：{path.stat().st_size} 字节，限制为 {MAX_FILE_BYTES} 字节。"
        )

    try:
        content = path.read_text(encoding="utf-8")
    except UnicodeDecodeError as error:
        raise ValueError("示例只支持 UTF-8 文本文件。") from error

    READ_VERSIONS[path] = path.stat().st_mtime_ns
    return {
        "ok": True,
        "file_path": str(path.relative_to(WORKSPACE_ROOT)),
        "content": truncate_text(content),
        "line_count": len(content.splitlines()),
    }


# write_file：创建或覆盖文件；已有文件必须先 read_file，再经用户确认。
def write_file(file_path: str, content: str) -> dict[str, Any]:
    path = resolve_workspace_path(file_path)
    encoded = content.encode("utf-8")
    if len(encoded) > MAX_FILE_BYTES:
        raise ValueError(f"写入内容超过 {MAX_FILE_BYTES} 字节限制。")

    action = "创建"
    if path.exists():
        if not path.is_file():
            raise ValueError(f"路径不是文件：{file_path}")
        if READ_VERSIONS.get(path) != path.stat().st_mtime_ns:
            raise ValueError("已有文件必须先调用 read_file，确认最新内容后才能覆盖。")
        action = "覆盖"

    relative_path = path.relative_to(WORKSPACE_ROOT)
    if not confirm_action(f"{action}文件 {relative_path}"):
        return {"ok": False, "error": "用户拒绝写入文件。"}

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")
    READ_VERSIONS[path] = path.stat().st_mtime_ns
    return {
        "ok": True,
        "action": action,
        "file_path": str(relative_path),
        "bytes_written": len(encoded),
    }


# run_python_script：使用当前解释器执行脚本。
# 参数以列表形式传入且 shell=False，避免把模型输出拼成一整段 Shell 命令。
def run_python_script(
    script_path: str,
    arguments: list[str] | None = None,
    timeout_seconds: int = DEFAULT_TIMEOUT_SECONDS,
) -> dict[str, Any]:
    path = resolve_workspace_path(script_path)
    if not path.exists() or not path.is_file():
        raise FileNotFoundError(f"脚本不存在：{script_path}")
    if path.suffix.lower() != ".py":
        raise ValueError("教学示例只允许执行 .py 脚本。")
    if not 1 <= timeout_seconds <= 120:
        raise ValueError("timeout_seconds 必须在 1 到 120 之间。")
    if arguments is None:
        arguments = []
    if not isinstance(arguments, list) or not all(
        isinstance(argument, str) for argument in arguments
    ):
        raise TypeError("arguments 必须是字符串数组。")

    relative_path = path.relative_to(WORKSPACE_ROOT)
    if not confirm_action(f"执行脚本 {relative_path}（脚本拥有当前 Windows 用户权限）"):
        return {"ok": False, "error": "用户拒绝执行脚本。"}

    command = [sys.executable, str(path), *(arguments or [])]
    environment = os.environ.copy()
    environment.update({"PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"})

    try:
        result = subprocess.run(
            command,
            cwd=WORKSPACE_ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout_seconds,
            shell=False,
            env=environment,
            check=False,
        )
    except subprocess.TimeoutExpired as error:
        # Windows 上超时异常中的输出有时仍是 bytes，先统一转成字符串。
        stdout = (
            error.stdout.decode("utf-8", errors="replace")
            if isinstance(error.stdout, bytes)
            else error.stdout or ""
        )
        stderr = (
            error.stderr.decode("utf-8", errors="replace")
            if isinstance(error.stderr, bytes)
            else error.stderr or ""
        )
        return {
            "ok": False,
            "error": f"脚本执行超过 {timeout_seconds} 秒，已终止。",
            "stdout": truncate_text(stdout),
            "stderr": truncate_text(stderr),
        }

    return {
        "ok": result.returncode == 0,
        "exit_code": result.returncode,
        "stdout": truncate_text(result.stdout),
        "stderr": truncate_text(result.stderr),
    }


# get_weather：先把城市名称转换为经纬度，再查询该位置的当前天气。
# Open-Meteo 是无需 API Key 的只读服务，适合演示 Agent 调用外部 API。
def get_weather(city: str) -> dict[str, Any]:
    if not isinstance(city, str):
        raise TypeError("city 必须是字符串。")
    normalized_city = city.strip()
    if not normalized_city:
        raise ValueError("city 不能为空。")
    if len(normalized_city) > 80:
        raise ValueError("city 长度不能超过 80 个字符。")

    try:
        with httpx.Client(
            timeout=WEATHER_API_TIMEOUT_SECONDS,
            follow_redirects=True,
        ) as http_client:
            location_response = http_client.get(
                "https://geocoding-api.open-meteo.com/v1/search",
                params={
                    "name": normalized_city,
                    "count": 1,
                    "language": "zh",
                    "format": "json",
                },
            )
            location_response.raise_for_status()
            location_data = location_response.json()
            if not isinstance(location_data, dict):
                raise TypeError("城市查询服务返回的不是 JSON 对象。")
            locations = location_data.get("results") or []
            if not locations:
                return {
                    "ok": False,
                    "error": f"没有找到城市：{normalized_city}",
                }

            location = locations[0]
            weather_response = http_client.get(
                "https://api.open-meteo.com/v1/forecast",
                params={
                    "latitude": location["latitude"],
                    "longitude": location["longitude"],
                    "current": (
                        "temperature_2m,apparent_temperature,"
                        "relative_humidity_2m,precipitation,weather_code,"
                        "wind_speed_10m"
                    ),
                    "timezone": "auto",
                    "forecast_days": 1,
                },
            )
            weather_response.raise_for_status()
            weather_data = weather_response.json()
            if not isinstance(weather_data, dict):
                raise TypeError("天气服务返回的不是 JSON 对象。")
    except httpx.HTTPError as error:
        raise OSError(f"天气服务请求失败：{error}") from error
    except (KeyError, TypeError, ValueError) as error:
        raise ValueError("天气服务返回了无法识别的数据。") from error

    current = weather_data.get("current") or {}
    current_units = weather_data.get("current_units") or {}
    weather_code = current.get("weather_code")
    return {
        "ok": True,
        "query": normalized_city,
        "location": {
            "name": location.get("name"),
            "administrative_area": location.get("admin1"),
            "country": location.get("country"),
            "latitude": location.get("latitude"),
            "longitude": location.get("longitude"),
            "timezone": weather_data.get("timezone"),
        },
        "current": {
            "time": current.get("time"),
            "condition": WEATHER_CODE_DESCRIPTIONS.get(weather_code, "未知天气"),
            "weather_code": weather_code,
            "temperature": current.get("temperature_2m"),
            "temperature_unit": current_units.get("temperature_2m"),
            "apparent_temperature": current.get("apparent_temperature"),
            "apparent_temperature_unit": current_units.get("apparent_temperature"),
            "relative_humidity": current.get("relative_humidity_2m"),
            "relative_humidity_unit": current_units.get("relative_humidity_2m"),
            "precipitation": current.get("precipitation"),
            "precipitation_unit": current_units.get("precipitation"),
            "wind_speed": current.get("wind_speed_10m"),
            "wind_speed_unit": current_units.get("wind_speed_10m"),
        },
    }


# 1.3 注册并分发工具
#
# 模型返回的是工具名称字符串，程序通过注册表找到真正的 Python 函数。
# 这种“名称 -> 函数”的映射与 mini-agent 的 tools_by_name + dispatch 一致。
TOOL_FUNCTIONS = {
    "read_file": read_file,
    "write_file": write_file,
    "run_python_script": run_python_script,
    "get_weather": get_weather,
}


# dispatch_tool 是模型输出与本地函数之间的桥梁：
# 1. 把模型生成的 JSON 参数解析为字典。
# 2. 根据工具名称从注册表查找函数。
# 3. 使用 **arguments 调用函数。
# 4. 把成功结果或错误信息统一序列化为 JSON，交还给模型。
#
# 工具异常不直接终止对话，而是作为观察结果返回，让模型有机会修正参数。
def dispatch_tool(tool_name: str, arguments_json: str) -> str:
    try:
        arguments = json.loads(arguments_json or "{}")
        if not isinstance(arguments, dict):
            raise TypeError("工具参数必须是 JSON 对象。")

        tool_function = TOOL_FUNCTIONS.get(tool_name)
        if tool_function is None:
            raise ValueError(f"未知工具：{tool_name}")

        result = tool_function(**arguments)
    except (TypeError, ValueError, OSError, json.JSONDecodeError) as error:
        result = {"ok": False, "error": str(error)}

    return json.dumps(result, ensure_ascii=False)


# Agnes 提供 OpenAI 兼容接口，因此可以继续使用 OpenAI SDK。
# Base URL 和模型提供教学默认值；API 密钥没有默认值，必须从 .env 读取。
def create_client() -> tuple[OpenAI, str, str]:
    load_dotenv(WORKSPACE_ROOT / ".env")
    base_url = os.getenv("LLM_BACKEND_BASE_URL") or DEFAULT_BASE_URL
    api_key = os.getenv("LLM_BACKEND_API_KEY")
    model = os.getenv("LLM_MODEL") or DEFAULT_MODEL

    if not api_key:
        raise SystemExit("请先在项目根目录 .env 中填写 LLM_BACKEND_API_KEY。")

    client = OpenAI(base_url=base_url, api_key=api_key)
    return client, model, base_url


# ============================================================
# 2. 实现 Agent 的 Tools 调用循环
# ============================================================
# system prompt 告诉模型工具使用策略；TOOLS 则提供严格的参数结构。
# 两者作用不同：prompt 负责行为指导，JSON Schema 负责参数约束。
SYSTEM_PROMPT = f"""你是一个具有本地工具调用能力的智能测试助手，请使用中文回答。
项目工作区是：{WORKSPACE_ROOT}
需要查看文件时调用 read_file；需要写文件时调用 write_file；需要验证 Python 脚本时调用 run_python_script。
需要查询城市当前天气时调用 get_weather，不要凭记忆编造实时天气。
覆盖已有文件前必须先读取。不要访问 .env、.git 或 .venv。
工具执行失败时，请根据错误信息修正参数或向用户解释原因。
"""


# 模型请求工具时，必须先把包含 tool_calls 的 assistant 消息原样加入历史。
# 下一条 role=tool 消息需要与这条请求配对，否则 API 会拒绝消息序列。
def build_assistant_message(content: str, tool_calls: list[dict[str, Any]]) -> dict:
    message: dict[str, Any] = {"role": "assistant", "content": content or None}
    if tool_calls:
        message["tool_calls"] = tool_calls
    return message


# 一次用户提问可能触发多次模型请求：
# 用户问题 -> 模型请求工具 -> 本地执行 -> 模型读取结果 -> 最终回答。
# for 循环就是最小 Agent 的“决策 -> 行动 -> 观察”循环。
def run_agent_turn(
    client: OpenAI,
    model: str,
    messages: list[ChatCompletionMessageParam],
    logger: logging.Logger,
    turn_number: int,
) -> None:
    for api_call_number in range(1, MAX_TOOL_ROUNDS + 1):
        # 2.1 把对话历史和工具说明一起发给模型。
        # tool_choice="auto" 表示由模型决定直接回答还是调用一个或多个工具。
        # TOOLS 已在会话开始时完整记录；详细消息也会在各阶段和会话结束时
        # 分别记录。这里只保留请求摘要，避免每次请求都复制整段历史。
        message_roles = [str(message.get("role", "unknown")) for message in messages]
        log_block(
            logger,
            f"TURN {turn_number} | LLM REQUEST {api_call_number}",
            "\n".join(
                [
                    f"model: {model}",
                    "stream: false",
                    "tool_choice: auto",
                    "tools: 见 SESSION START",
                    f"消息数量: {len(messages)}",
                    f"消息角色: {' -> '.join(message_roles)}",
                ]
            ),
        )
        print(f"\n{YELLOW}[模型请求 {api_call_number}] 正在分析...{RESET}")
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
            stream=False,
        )

        # 2.2 非流式响应一次性返回完整文本和 tool_calls，便于讲解模型决策、
        # 本地执行和结果回传这三个阶段。
        if not response.choices:
            raise RuntimeError("模型响应中没有 choices。")

        choice = response.choices[0]
        response_message = choice.message
        assistant_text = response_message.content or ""
        # 2.3 将 SDK 对象整理成 OpenAI messages 规定的 tool_calls 结构。
        completed_calls = [
            {
                "id": tool_call.id,
                "type": "function",
                "function": {
                    "name": tool_call.function.name,
                    "arguments": tool_call.function.arguments or "{}",
                },
            }
            for tool_call in response_message.tool_calls or []
        ]
        # 2.4 先保存模型的 assistant 消息，再添加对应的工具结果。
        assistant_message = build_assistant_message(assistant_text, completed_calls)
        messages.append(assistant_message)
        response_sections = [
            f"response_id: {response.id}",
            f"finish_reason: {choice.finish_reason or 'unknown'}",
        ]
        if response.usage is not None:
            response_sections.extend(["", "[USAGE]", json_for_log(response.usage)])
        if assistant_text:
            response_sections.extend(["", "[CONTENT]", assistant_text])
        if completed_calls:
            tool_names = [call["function"]["name"] for call in completed_calls]
            response_sections.extend(
                ["", f"[DECISION] 调用工具: {', '.join(tool_names)}"]
            )
        log_block(
            logger,
            f"TURN {turn_number} | LLM RESPONSE {api_call_number}",
            "\n".join(response_sections).rstrip(),
        )

        # 2.5 没有 tool_calls，说明模型已经给出最终回答，Agent 循环结束。
        if not completed_calls:
            log_block(
                logger,
                f"TURN {turn_number} | COMPLETE",
                f"模型请求次数: {api_call_number}",
            )
            print(f"\n{GREEN}[最终回答]{RESET}\n{assistant_text}\n")
            return

        if assistant_text:
            print(f"{YELLOW}[模型说明]{RESET} {assistant_text}")
        tool_names = ", ".join(
            tool_call["function"]["name"] for tool_call in completed_calls
        )
        print(f"{YELLOW}[模型决策] 调用工具：{tool_names}{RESET}")

        # 2.6 本地依次执行模型请求的工具。
        # 一个响应可能包含多个 tool_calls，所以这里需要遍历执行。
        for tool_call in completed_calls:
            function = tool_call["function"]
            tool_name = function["name"]
            print(f"{YELLOW}[执行工具] {tool_name}{RESET}")
            log_block(
                logger,
                f"TURN {turn_number} | TOOL CALL",
                "\n".join(
                    [
                        f"模型请求: {api_call_number}",
                        f"名称: {tool_name}",
                        f"ID: {tool_call['id']}",
                        "参数:",
                        format_payload(function["arguments"]),
                    ]
                ),
            )
            tool_result = dispatch_tool(tool_name, function["arguments"])
            display_result = truncate_text(tool_result, MAX_DISPLAY_CHARS)
            print(f"{YELLOW}[工具结果] {display_result}{RESET}")

            # 2.7 用 role="tool" 返回观察结果。
            # tool_call_id 必须使用模型原请求中的 id，模型才能知道该结果
            # 对应哪一次工具调用。添加后，循环会再次请求模型继续判断。
            tool_message = {
                "role": "tool",
                "tool_call_id": tool_call["id"],
                "content": tool_result,
            }
            messages.append(tool_message)
            log_block(
                logger,
                f"TURN {turn_number} | TOOL RESULT",
                "\n".join(
                    [
                        f"模型请求: {api_call_number}",
                        f"名称: {tool_name}",
                        f"ID: {tool_call['id']}",
                        "结果:",
                        format_payload(tool_result),
                    ]
                ),
            )

    log_block(
        logger,
        f"TURN {turn_number} | MAX TOOL ROUNDS",
        f"已达到最大工具调用轮数: {MAX_TOOL_ROUNDS}",
    )
    raise RuntimeError(f"连续工具调用超过 {MAX_TOOL_ROUNDS} 轮，已停止本次请求。")


# ============================================================
# 3. 开启多轮对话
# ============================================================
# 外层 while 管理“用户的多轮对话”，内层 run_agent_turn 管理“一轮中的
# 多次工具调用”。这两个循环不要混淆。
def main() -> None:
    # 日志必须在客户端之前创建，这样配置错误也能留下排查记录。
    logger, log_path = create_session_logger()
    try:
        client, model, base_url = create_client()
    except SystemExit as error:
        log_block(logger, "CONFIG ERROR", str(error))
        close_session_logger(logger)
        raise

    messages: list[ChatCompletionMessageParam] = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ]
    turn_number = 0

    # 只记录可公开的模型配置，绝不把 API Key 写入日志。
    log_block(
        logger,
        "SESSION START",
        "\n".join(
            [
                f"模型: {model}",
                f"接口地址: {base_url}",
                f"工作区: {WORKSPACE_ROOT}",
                f"日志文件: {log_path}",
                "",
                "[SYSTEM PROMPT]",
                SYSTEM_PROMPT,
                "[TOOLS]",
                json_for_log(TOOLS),
            ]
        ),
    )

    print("工具对话已启动，输入 exit 退出。")
    print(f"当前模型：{model}")
    print(f"会话日志：{log_path}")
    print("示例：读取 README.md，或创建并执行一个 Python 测试脚本。\n")

    try:
        while True:
            try:
                raw_user_input = input(f"{GREEN}你：")
            except (EOFError, KeyboardInterrupt) as error:
                print(RESET, end="")
                log_block(
                    logger,
                    "SESSION INPUT END",
                    f"原因: {type(error).__name__}",
                )
                print("\n对话结束")
                break

            print(RESET, end="")
            user_input = raw_user_input.strip()

            if user_input.lower() in {"exit", "quit", "q"}:
                log_block(logger, "USER EXIT", f"输入: {raw_user_input}")
                print("对话结束")
                break
            if not user_input:
                log_block(logger, "USER EMPTY INPUT")
                continue

            turn_number += 1

            # 用户消息先进入历史；模型才能结合它和之前的工具结果继续推理。
            # 同时记录本轮起点，发生异常时回滚本轮消息，不污染下一次对话。
            turn_start = len(messages)
            messages.append({"role": "user", "content": user_input})
            log_block(
                logger,
                f"TURN {turn_number} | USER",
                user_input,
            )

            try:
                run_agent_turn(
                    client,
                    model,
                    messages,
                    logger,
                    turn_number,
                )
            except (OpenAIError, OSError, RuntimeError, EOFError) as error:
                # 回滚前先记录失败现场和完整 traceback，便于还原调用过程。
                logger.exception(
                    "%s",
                    "\n".join(
                        [
                            "=" * 80,
                            f"TURN {turn_number} | ERROR",
                            "-" * 80,
                            f"类型: {type(error).__name__}",
                            "",
                            "[ROLLBACK 前完整历史]",
                            format_messages(messages),
                        ]
                    ),
                )
                del messages[turn_start:]
                log_block(
                    logger,
                    f"TURN {turn_number} | ROLLBACK",
                    "本轮消息已从会话历史中移除。",
                )
                print(f"\n请求失败：{error}\n")
    finally:
        # 无论正常退出还是发生未处理异常，都写入最终的全部对话历史。
        log_block(
            logger,
            "SESSION END | COMPLETE HISTORY",
            f"总轮数: {turn_number}\n\n{format_messages(messages)}",
        )
        close_session_logger(logger)


if __name__ == "__main__":
    main()
