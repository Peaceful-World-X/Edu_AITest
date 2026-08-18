# 访问 https://apihub.agnes-ai.com 获取 API 密钥。

# ============================================================
# 1. 准备图片生成客户端
# ============================================================
# Agnes 兼容 OpenAI SDK，只需指定它的 API 地址和模型。
import base64
import os
import time
from pathlib import Path
from threading import Event, Thread
from urllib.request import urlopen

from dotenv import load_dotenv
from openai import OpenAI


MODEL = "agnes-image-2.0-flash"
OUTPUT_PATH = Path(__file__).with_name("generated_image.png")

# 从项目根目录的 .env 读取 API 地址和密钥。
load_dotenv(Path(__file__).resolve().parents[1] / ".env")
base_url = os.getenv("AGNES_BASE_URL")
api_key = os.getenv("AGNES_API_KEY")

if not base_url:
    raise SystemExit("请先在项目根目录 .env 中填写 AGNES_BASE_URL。")
if not api_key:
    raise SystemExit("请先在项目根目录 .env 中填写 AGNES_API_KEY。")

client = OpenAI(base_url=base_url, api_key=api_key)


def show_timer(stop_event: Event, start_time: float) -> None:
    """在等待 API 响应时，每秒刷新一次已等待时间。"""
    while not stop_event.wait(1):
        elapsed = int(time.perf_counter() - start_time)
        print(f"\r正在生成图片，已等待 {elapsed} 秒...", end="", flush=True)


# ============================================================
# 2. 调用模型生成图片
# ============================================================
# SDK 会向 /v1/images/generations 发送 POST 请求。
prompt = input("请输入图片描述：").strip()

if not prompt:
    raise SystemExit("图片描述不能为空。")

start_time = time.perf_counter()
stop_event = Event()
timer = Thread(target=show_timer, args=(stop_event, start_time), daemon=True)

print("正在生成图片，已等待 0 秒...", end="", flush=True)
timer.start()

try:
    result = client.images.generate(
        model=MODEL,
        prompt=prompt,
        n=1,
        size="1024x1024",
    )
finally:
    stop_event.set()
    timer.join()
    print()

elapsed = time.perf_counter() - start_time
print(f"图片生成请求完成，共用时 {elapsed:.1f} 秒。")


# ============================================================
# 3. 保存生成的图片
# ============================================================
# 不手动指定 response_format，由 Agnes 选择它支持的返回格式。
# 下面的保存逻辑同时兼容图片 URL 和 Base64 数据。
if not result.data:
    raise RuntimeError("接口未返回图片数据。")

image = result.data[0]

if image.url:
    with urlopen(image.url, timeout=120) as response:
        OUTPUT_PATH.write_bytes(response.read())
elif image.b64_json:
    OUTPUT_PATH.write_bytes(base64.b64decode(image.b64_json))
else:
    raise RuntimeError("返回结果中没有图片 URL 或 Base64 数据。")

print(f"图片已保存：{OUTPUT_PATH}")
