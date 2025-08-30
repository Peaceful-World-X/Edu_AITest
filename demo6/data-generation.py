import json
import tkinter as tk
from tkinter import filedialog, scrolledtext, messagebox
import threading
from openai import OpenAI
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class GPTClient:
    def __init__(self,
                 api_key: str,
                 base_url: str,
                 model: str,
                 temperature: float = 0.25,
                 ):
        self.client = OpenAI(
            api_key=api_key,
            base_url=base_url,
        )
        self.model = model
        self.temperature = temperature

    def _build_messages(self, history: list, system_command: str, user_command: str) -> list:
        messages = []
        if system_command:
            messages.append({"role": "system", "content": system_command})
        if history:
            messages.extend(history)
        if user_command:
            messages.append({"role": "user", "content": user_command})
        return messages

    def chat(self, history: list, system_command: str, user_command: str) -> str:
        messages = self._build_messages(history, system_command, user_command)
        try:
            completion = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=self.temperature
            )
            if not completion.choices:
                logger.error("API返回空choices")
                return ""
            return completion.choices[0].message.content or ""
        except Exception as e:
            logger.error(f"API调用错误: {type(e).__name__}: {str(e)}")
            return ""

class FunctionAnalyzerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("C函数代码分析工具")
        self.root.geometry("1000x800")

        # 初始化GPT客户端
        self.gpt_client = GPTClient(
            base_url="https://api-inference.modelscope.cn/v1/",
            api_key="**************************************",  # 用户需要在GUI中输入
            model="Pro/deepseek-ai/DeepSeek-V3",
            temperature=0.25
        )

        # 存储所有分析结果的列表
        self.all_results = []

        # 创建UI组件
        self.create_widgets()

    def create_widgets(self):
        # 文件上传区域
        self.file_frame = tk.LabelFrame(self.root, text="上传JSON文件", padx=5, pady=5)
        self.file_frame.pack(fill="x", padx=10, pady=5)

        self.file_path = tk.StringVar()
        self.file_entry = tk.Entry(self.file_frame, textvariable=self.file_path, width=70)
        self.file_entry.pack(side="left", padx=5)

        self.browse_btn = tk.Button(self.file_frame, text="浏览", command=self.browse_file)
        self.browse_btn.pack(side="left", padx=5)

        self.analyze_btn = tk.Button(self.file_frame, text="分析函数", command=self.start_analysis)
        self.analyze_btn.pack(side="left", padx=5)

        # 结果显示区域
        self.result_frame = tk.LabelFrame(self.root, text="分析结果", padx=5, pady=5)
        self.result_frame.pack(fill="both", expand=True, padx=10, pady=5)

        self.result_text = scrolledtext.ScrolledText(self.result_frame, wrap=tk.WORD, width=120, height=40)
        self.result_text.pack(fill="both", expand=True, padx=5, pady=5)

        # 底部按钮区域
        self.button_frame = tk.Frame(self.root)
        self.button_frame.pack(fill="x", padx=10, pady=5)

        self.save_btn = tk.Button(self.button_frame, text="保存结果", command=self.save_results)
        self.save_btn.pack(side="right", padx=5)

        # 状态栏
        self.status_var = tk.StringVar()
        self.status_var.set("准备就绪")
        self.status_bar = tk.Label(self.root, textvariable=self.status_var, bd=1, relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(fill="x", padx=10, pady=5)

    def browse_file(self):
        file_path = filedialog.askopenfilename(filetypes=[("JSON files", "*.json")])
        if file_path:
            self.file_path.set(file_path)

    def start_analysis(self):
        file_path = self.file_path.get()
        if not file_path:
            messagebox.showerror("错误", "请先选择JSON文件")
            return

        try:
            with open(file_path, 'r') as f:
                functions_data = json.load(f)
        except Exception as e:
            messagebox.showerror("错误", f"无法读取文件: {str(e)}")
            return

        # 清空之前的结果
        self.all_results = []
        self.result_text.delete(1.0, tk.END)

        # 禁用按钮防止重复点击
        self.analyze_btn.config(state=tk.DISABLED)
        self.status_var.set("正在分析...")

        # 在新线程中执行分析，避免界面冻结
        analysis_thread = threading.Thread(
            target=self.analyze_functions,
            args=(functions_data,),
            daemon=True
        )
        analysis_thread.start()

    def analyze_functions(self, functions_data):
        """分析JSON文件中的所有函数"""
        try:
            for func_name, func_data in functions_data.items():
                self.analyze_function(func_name, func_data)

            self.status_var.set("分析完成")
        except Exception as e:
            self.status_var.set(f"分析出错: {str(e)}")
            messagebox.showerror("错误", f"分析过程中出错: {str(e)}")
        finally:
            self.root.after(0, lambda: self.analyze_btn.config(state=tk.NORMAL))

    def analyze_function(self, func_name, func_data):
        """分析单个函数"""
        # 显示当前分析进度
        self.append_result(f"\n=== 开始分析函数: {func_name} ===\n")

        # 获取原始代码
        original_code = func_data.get("code", "")
        return_type = func_data.get("return_type", "")
        parameters = func_data.get("parameters", "")

        # 1. 生成修正代码
        self.append_result("\n[修正代码]\n")
        fixed_code = self.generate_fixed_code(original_code)
        self.append_result(fixed_code + "\n")

        # 2. 生成需求描述
        self.append_result("\n[需求描述]\n")
        requirement = self.generate_requirement(func_name, return_type, parameters, fixed_code)
        self.append_result(requirement + "\n")

        # 3. 生成缺陷代码
        self.append_result("\n[缺陷代码]\n")
        mutated_code = self.generate_mutated_code(fixed_code)
        self.append_result(mutated_code + "\n")

        # 4. 生成测试用例集
        self.append_result("\n[测试用例集]\n")
        test_cases = self.generate_test_cases(func_name, return_type, parameters, requirement, mutated_code)
        for test_case in test_cases:
            self.append_result(json.dumps(test_case, indent=4, ensure_ascii=False) + "\n")

        # 5. 生成质量评估
       # self.append_result("\n[质量评估]\n")
       # quality_assessment = self.generate_quality_assessment(requirement, fixed_code, mutated_code, test_cases)
       # self.append_result(quality_assessment + "\n")

        # 创建完整的数据点
        data_point = {
            "function_name": func_name,
            "requirement": requirement,
           # "fixed_code": fixed_code,
            "mutated_code": mutated_code,
            "test_cases": test_cases,
           # "quality_assessment": quality_assessment
        }

        # 添加到结果列表
        self.all_results.append(data_point)

        # 显示完整的数据点
        self.append_result("\n[完整数据点]\n")
        self.append_result(json.dumps(data_point, indent=4, ensure_ascii=False) + "\n")

    def save_results(self):
        """保存所有分析结果到JSON文件"""
        if not self.all_results:
            messagebox.showwarning("警告", "没有可保存的分析结果")
            return

        # 弹出文件保存对话框
        file_path = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json")],
            title="保存分析结果"
        )

        if not file_path:  # 用户取消了保存
            return

        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(self.all_results, f, indent=4, ensure_ascii=False)
            messagebox.showinfo("成功", f"分析结果已保存到: {file_path}")
            self.status_var.set(f"结果已保存到: {file_path}")
        except Exception as e:
            messagebox.showerror("错误", f"保存文件失败: {str(e)}")
            self.status_var.set(f"保存失败: {str(e)}")

    def append_result(self, text):
        """将文本追加到结果显示区域"""
        self.root.after(0, lambda: self.result_text.insert(tk.END, text))
        self.root.after(0, lambda: self.result_text.see(tk.END))

    def generate_fixed_code(self, original_code):
        """生成修正后的代码"""
        system_command = "你是一个专业的C语言代码分析助手，擅长发现和修复代码中的问题。"
        user_command = f"""
        请检查以下C函数代码，识别可能的内在缺陷。若存在缺陷，则修复。

        原始代码:
        {original_code}

        请返回修正后的完整代码，并用一句话简单说明。
        """
        return self.gpt_client.chat([], system_command, user_command)

    def generate_requirement(self, func_name, return_type, parameters, fixed_code):
        """生成函数需求描述"""
        system_command = "你是一个专业的C语言代码分析助手。"
        user_command = f"""
        请为以下C函数代码生成清晰的需求描述。

        函数名称: {func_name}
        返回类型: {return_type}
        参数: {parameters}
        代码:
        {fixed_code}

        请用中文描述这个函数的需求，按照IPO（输入、处理、输出）格式，分条展示。不用添加其他任何说明。
        """
        return self.gpt_client.chat([], system_command, user_command)

    def generate_mutated_code(self, fixed_code):
        """生成有缺陷的变异代码"""
        system_command = "你是一个专业的C语言代码分析助手，擅长创建有意义的代码变异。"
        user_command = f"""
        请为以下C函数代码创建一个变异版本。变异应该给代码随机注入一个微小缺陷，参考C语言变异算子：
        1. **AOR**（算术运算符替换）：替换 `+`、`-`、`*`、`/`、`%`。
        2. **ROR**（关系运算符替换）：如 `>` → `<`，`==` → `!=`。
        3. **COR**（条件运算符替换）：如 `&&`、`||` 变异。
        4. **SDL**（语句删除）：如 `sum += x;` 直接移除。
        5. **ASR**（赋值运算符替换）：如 `+=` → `-=`，`*=` → `/=`。
        6. **LOR**（逻辑运算符替换）：如 `&&` → `||`。

        代码:
        {fixed_code}

        请返回变异后的完整代码，不用加入任何前缀和后缀说明。
        """
        return self.gpt_client.chat([], system_command, user_command)

    def generate_test_cases(self, func_name, return_type, parameters, requirement, mutated_code):
        """生成测试用例集"""
        system_command = """
        你是一个专业的C语言测试用例生成器。
        """

        user_command = f"""
        请根据需求描述和变异代码生成测试用例：

        === 需求描述 ===
        {requirement}

        === 变异代码 ===
        {mutated_code}

        请严格按照以下要求：
        1. 只返回JSON格式的测试用例数组
        2. 不要包含任何额外解释或文本
        3. 每个测试用例必须包含：
        - input: 输入参数值，请你自行设计
        - expected_output: 按照需求描述得到的预期输出，按照需求描述给定
        - mutated_output: 按照变异代码得到的变异输出，按照变异代码给定
        - detected_mutation: 布尔值，expected_output与mutated_output不一致则为true,否则为false。
        4.以最少的测试用例数量，让所有测试用例共同实现需求覆盖、结构覆盖、缺陷覆盖。

        请返回如下格式的JSON：
        [
            {{
                "input": "参数值","expected_output": "预期值","mutated_output": "变异输出","detected_mutation": true/false
            }},
            ...
        ]
        """

        response = self.gpt_client.chat([], system_command, user_command)
        logger.info(f"原始API响应: {response}")  # 记录日志

        try:
            # 尝试提取可能的JSON部分（如果API返回了额外文本）
            start_idx = response.find('[')
            end_idx = response.rfind(']') + 1
            json_str = response[start_idx:end_idx]
            return json.loads(json_str)
        except (json.JSONDecodeError, ValueError) as e:
            logger.error(f"JSON解析失败: {e}\n响应内容: {response}")
            return [{"error": "测试用例生成失败", "details": str(e)}]

    def generate_quality_assessment(self, requirement, fixed_code, mutated_code, test_cases):
        """生成代码质量评估"""
        system_command = "你是一个专业的C语言代码质量评估专家。"
        user_command = f"""
        请根据以下需求描述、C函数修正代码和变异代码，对生成的测试用例集进行质量评估，包括但不限于以下方面:
        (1)需求-代码相符合
        (2)缺陷代码能够触发错误
        (3)测试用例实现需求覆盖、结构覆盖、缺陷覆盖

        需求描述:
        {requirement}
        修正代码:
        {fixed_code}
        变异代码:
        {mutated_code}
        测试用例集:
        {test_cases}

        进行0-100的评分。进行简单说明即可，不要太过繁琐。
        """
        return self.gpt_client.chat([], system_command, user_command)

if __name__ == "__main__":
    root = tk.Tk()
    app = FunctionAnalyzerApp(root)
    root.mainloop()