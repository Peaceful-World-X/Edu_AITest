from openai import OpenAI

"""
    魔塔大模型API申请（每天免费2000次）
    1. 魔塔社区注册账号 www.modelscope.cn/home
    2. 申请大模型API www.modelscope.cn/my/myaccesstoken
    3. 查看所有开源模型并使用 www.modelscope.cn/models
"""

API = "************************************"        # 请替换为您的 API
model = "deepseek-ai/DeepSeek-V3"                   # DeepSeek-R1 有链式思维
client = OpenAI(
    api_key=API,
    base_url="https://api-inference.modelscope.cn/v1/"
)


def call_model(messages, model=model, temperature=0.7, max_tokens=9600):
    """调用DeepSeek-R1模型"""
    try:
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"API调用出错: {str(e)}"
