# ============================================================
# 1. 准备模型客户端
# ============================================================
# OpenAI SDK 可调用兼容 OpenAI 协议的 Dahl 在线接口。
# python-dotenv 用于从 .env 文件安全读取 API 配置。
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI
from openai.types.chat import ChatCompletionMessageParam


# 配置终端显示颜色。
# ANSI 颜色码会让“你：”和用户输入显示为绿色。
GREEN = "\033[32m"
RESET = "\033[0m"


# 配置在线 API 
# 从 .env 读取 API 地址和密钥并创建在线客户端。
# 访问 https://inference.dahl.global/#models 获取 API 密钥。
# .env 放在项目根目录，内容为：
# DAHL_BASE_URL=https://inference.dahl.global/v1
# DAHL_API_KEY=dahl_你的密钥
MODEL = "MiniMaxAI/MiniMax-M2.7"
load_dotenv(Path(__file__).resolve().parents[1] / ".env")
base_url = os.getenv("DAHL_BASE_URL")
api_key = os.getenv("DAHL_API_KEY")
if not base_url:
    raise SystemExit("请先在项目根目录 .env 中填写 DAHL_BASE_URL。")
if not api_key:
    raise SystemExit("请先在项目根目录 .env 中填写 DAHL_API_KEY。")
client = OpenAI(base_url=base_url, api_key=api_key)

# ============================================================
# 2. 初始化对话历史
# ============================================================
# system 设定 AI 的身份；之后还会追加 user 和 assistant 消息。
# 每次都将完整 messages 传给模型，即可实现多轮对话。
messages: list[ChatCompletionMessageParam] = [
    {"role": "system", "content": "你是一个智能测试助手，请使用中文回答问题。"}
]


# ============================================================
# 3. 开启流式多轮对话
# ============================================================
print("在线对话已启动，输入 exit 退出。\n")

while True:
    # 3.1 读取用户输入，输入完成后恢复终端默认颜色。
    user_input = input(f"{GREEN}你：").strip()
    print(RESET, end="")

    if user_input.lower() in {"exit", "quit", "q"}:
        print("对话结束")
        break

    if not user_input:
        continue

    # 3.2 将当前问题加入对话历史。
    messages.append({"role": "user", "content": user_input})

    try:
        # 3.3 调用在线模型。stream=True 表示边生成边返回。
        response_stream = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            stream=True,
        )

        # 3.4 逐块输出内容，flush=True 使文字立即显示。
        assistant_text = ""
        print("\nAI:", end="", flush=True)

        for chunk in response_stream:
            if not chunk.choices:
                continue

            content = chunk.choices[0].delta.content or ""
            if content:
                assistant_text += content
                print(content, end="", flush=True)

        print("\n")

        # 3.5 保存完整回答，下一轮对话时模型才能记住它。
        messages.append({"role": "assistant", "content": assistant_text})

    # 网络或 API 异常时，移除本次问题，避免它污染对话历史。
    except Exception as error:
        messages.pop()
        print(f"\n请求失败：{error}\n")
