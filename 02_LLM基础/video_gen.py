# 访问 https://apihub.agnes-ai.com 获取 API 密钥。

# ============================================================
# 1. 准备视频生成客户端
# ============================================================
# Agnes Video V2.0 不是同步返回，需要先创建任务再轮询。
import json
import os
import time
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen

from dotenv import load_dotenv


MODEL = "agnes-video-v2.0"
OUTPUT_PATH = Path(__file__).with_name("generated_video.mp4")

load_dotenv(Path(__file__).resolve().parents[1] / ".env")
api_base_url = os.getenv("AGNES_BASE_URL")
api_key = os.getenv("AGNES_API_KEY")

if not api_base_url:
    raise SystemExit("请先在项目根目录 .env 中填写 AGNES_BASE_URL。")
if not api_key:
    raise SystemExit("请先在项目根目录 .env 中填写 AGNES_API_KEY。")

api_base_url = api_base_url.rstrip("/")
service_url = api_base_url.removesuffix("/v1")
CREATE_URL = f"{api_base_url}/videos"

HEADERS = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json",
}


def request_json(url: str, method: str = "GET", body: dict | None = None) -> dict:
    """发送 JSON 请求并返回字典。"""
    data = json.dumps(body).encode("utf-8") if body is not None else None
    request = Request(url, data=data, headers=HEADERS, method=method)
    with urlopen(request, timeout=120) as response:
        return json.loads(response.read().decode("utf-8"))


# ============================================================
# 2. 创建视频生成任务
# ============================================================
prompt = input("请输入视频描述：").strip()

if not prompt:
    raise SystemExit("视频描述不能为空。")

payload = {
    "model": MODEL,
    "prompt": prompt,
    "width": 1152,
    "height": 768,
    # 121 满足 8n+1 规则，24 FPS 约为 5 秒。
    "num_frames": 121,
    "frame_rate": 24,
}

print("正在创建视频任务...")
created = request_json(CREATE_URL, method="POST", body=payload)
video_id = created.get("video_id")

if not video_id:
    raise RuntimeError(f"创建任务失败，未返回 video_id：{created}")

print(f"任务已创建：{video_id}")


# ============================================================
# 3. 轮询状态并保存视频
# ============================================================
# 当状态为 completed 时，返回数据中会包含视频 URL。
poll_url = (
    f"{service_url}/agnesapi?video_id={quote(video_id)}"
    f"&model_name={quote(MODEL)}"
)
start_time = time.perf_counter()

while True:
    status_data = request_json(poll_url)
    status = status_data.get("status", "unknown")
    progress = status_data.get("progress", 0)
    elapsed = int(time.perf_counter() - start_time)
    print(f"\r视频生成中：{status} {progress}%，已等待 {elapsed} 秒...", end="", flush=True)

    if status == "completed":
        print()
        video_url = status_data.get("url") or status_data.get("video_url")
        if not video_url:
            raise RuntimeError(f"任务完成但未返回视频 URL：{status_data}")

        with urlopen(video_url, timeout=300) as response:
            OUTPUT_PATH.write_bytes(response.read())
        break

    if status == "failed":
        raise RuntimeError(f"视频生成失败：{status_data.get('error')}")

    time.sleep(1)

elapsed = time.perf_counter() - start_time
print(f"视频已保存：{OUTPUT_PATH}（共用时 {elapsed:.1f} 秒）")
