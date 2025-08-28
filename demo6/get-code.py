import requests
import re
import os
import json
from urllib3.util.retry import Retry
from requests.adapters import HTTPAdapter

# GitHub 仓库信息
repo_owner = "AlgoGenesis"
repo_name = "C"

# 获取默认分支
branches_url = f"https://api.github.com/repos/{repo_owner}/{repo_name}/branches"
branches_response = requests.get(branches_url).json()
default_branch = branches_response[0]["name"] if isinstance(branches_response, list) else "main"

# 获取所有文件路径
api_url = f"https://api.github.com/repos/{repo_owner}/{repo_name}/git/trees/{default_branch}?recursive=1"
headers = {"Accept": "application/vnd.github.v3+json"}

# 创建带有重试机制的会话
session = requests.Session()
retries = Retry(total=5, backoff_factor=1, status_forcelist=[500, 502, 503, 504])
session.mount("https://", HTTPAdapter(max_retries=retries))

# 发起请求获取文件树
response = session.get(api_url, headers=headers)
data = response.json()

if "tree" not in data:
    print("获取仓库文件失败:", data)
    exit()

# 筛选出所有 .c 文件
c_files = [file["path"] for file in data["tree"] if file["path"].endswith(".c")]

# 创建文件夹存放代码
os.makedirs("downloaded_c_files", exist_ok=True)

# 提取完整函数
def extract_complete_function(code, start_index):
    """ 提取完整的 C 语言函数 """
    brace_count = 0
    function_code = ""
    in_function = False

    for i in range(start_index, len(code)):
        char = code[i]
        function_code += char

        if char == '{':
            brace_count += 1
            in_function = True
        elif char == '}':
            brace_count -= 1

        if in_function and brace_count == 0:
            break  # 结束函数提取

    return function_code

# 解析 C 代码中的函数
function_pattern = re.compile(
    r'\b(?!if|while|for|switch|typedef|return|struct)\s*(int|float|double|char\s*\*|long|short|unsigned|signed)\s+([a-zA-Z_]\w*)\s*\(([^)]*)\)\s*\{',
    re.MULTILINE
)

custom_functions = {}

for file_path in c_files:
    raw_url = f"https://raw.githubusercontent.com/{repo_owner}/{repo_name}/{default_branch}/{file_path}"
    try:
        file_content = session.get(raw_url).text
    except requests.exceptions.RequestException as e:
        print(f"请求文件 {file_path} 时出错: {e}")
        continue

    # 预处理：删除 #define 宏
    file_content = re.sub(r'#define\s+\w+\(.*?\).*', '', file_content)

    # 预处理：删除 typedef struct 结构
    file_content = re.sub(r'typedef\s+struct\s*\{.*?\}\s*\w+;', '', file_content, flags=re.DOTALL)

    # 提取自定义函数
    matches = function_pattern.finditer(file_content)

    for match in matches:
        return_type, func_name, params = match.groups()

        # **过滤无输入参数的函数**
        if params.strip() in ["", "void"]:
            continue  # 跳过无输入参数的函数

        function_code = extract_complete_function(file_content, match.start())

        # **过滤仅有声明的函数**
        if ";" in function_code.split("{")[0]:
            continue

        custom_functions[func_name] = {
            "return_type": return_type,
            "parameters": params,
            "code": function_code,
            "source_file": file_path
        }

    # 保存原始 .c 代码
    with open(f"downloaded_c_files/{file_path.replace('/', '_')}", "w", encoding="utf-8") as f:
        f.write(file_content)

# 保存到 JSON 文件
output_path = "functions_filtered.json"
with open(output_path, "w", encoding="utf-8") as json_file:
    json.dump(custom_functions, json_file, indent=4, ensure_ascii=False)

print(f"提取完成！所有具备输入和输出的函数已保存到 {output_path}")
