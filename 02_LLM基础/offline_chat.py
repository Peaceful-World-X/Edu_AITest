# ============================================================
# 1. 准备模型客户端
# ============================================================
# Llama 用于加载和调用本地 GGUF 模型。
from collections.abc import Iterator
from typing import cast

from llama_cpp import Llama
from llama_cpp.llama_types import ChatCompletionRequestMessage, CreateChatCompletionStreamResponse


# 配置终端显示颜色。
# ANSI 颜色码会让“你：”和用户输入显示为绿色。
GREEN = "\033[32m"
RESET = "\033[0m"


# 创建本地模型客户端。
# model_path：本地 GGUF 模型路径。
# n_ctx：模型能处理的上下文长度。
# n_threads：CPU 推理线程数。
llm = Llama(
    model_path="../models/Qwen3.5-0.8B-Q4_K_M.gguf",
    n_ctx=4096,
    n_threads=8,
    verbose=False,
)


# ============================================================
# 2. 初始化对话历史
# ============================================================
# system 设定 AI 的身份；之后还会追加 user 和 assistant 消息。
# 每次都将完整 messages 传给模型，即可实现多轮对话。
messages: list[ChatCompletionRequestMessage] = [
    {"role": "system", "content": "你是一个智能测试助手，请使用中文回答问题。"}
]


# ============================================================
# 3. 开启流式多轮对话
# ============================================================
print("离线对话已启动，输入 exit 退出。\n")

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

    # 3.3 调用本地模型。stream=True 表示边生成边返回。
    response_stream = cast(
        Iterator[CreateChatCompletionStreamResponse],
        llm.create_chat_completion(
            messages=messages,
            temperature=0.7,  # 数值越高，回答越具有随机性
            max_tokens=2048,  # 本次回答最多生成的 Token 数
            stream=True,
        ),
    )

    # 3.4 逐块输出内容，flush=True 使文字立即显示。
    assistant_text = ""
    print("\nAI:", end="", flush=True)

    for chunk in response_stream:
        if not chunk["choices"]:
            continue

        content = chunk["choices"][0]["delta"].get("content")
        if content:
            assistant_text += content
            print(content, end="", flush=True)

    print("\n")

    # 3.5 保存完整回答，下一轮对话时模型才能记住它。
    messages.append({"role": "assistant", "content": assistant_text})
