# ---
# jupyter:
#   jupytext:
#     cell_metadata_filter: -all
#     formats: ipynb,py:light
#     text_representation:
#       extension: .py
#       format_name: light
#       format_version: '1.5'
#       jupytext_version: 1.17.2
# ---

from client import call_model

requirement = """
测试项名称：飞机自动着陆系统功能测试
测试项标识：ALS-GN01
需求描述：当飞机高度低于500英尺且下降率超过1000英尺/分钟时，系统应自动触发下降率警告，将警告灯设置为红色闪烁状态，并发出连续警告音；当下降率恢复到安全范围（小于800英尺/分钟）后，警告灯恢复为绿色常亮，警告音停止。
"""

def role_based_prompt():
    """系统/用户对话角色提示：模拟专家对话"""

    prompt = f"""
作为专业的测试工程师，请你分析以下自动着陆系统的需求，并设计相应的测试方案：
需求：{requirement}
注意：不要使用md格式，直接用txt换行文本发给我即可。
请从你的专业角度，考虑各种边界条件和异常场景，输出对于该需求的测试分析，包括：
测试项描述
测试方法
充分性要求
通过准则
"""
    messages = [
        {"role": "system", "content": "你是一位拥有20年丰富经验的航空航天软件测试工程师，拥有15年的飞行控制系统测试经验。你特别擅长分析安全关键系统的测试需求，并能设计全面的测试用例来验证系统的可靠性。"},
        {"role": "user", "content": prompt}
    ]

    print("角色提示内容:")
    print(f"系统角色: {messages[0]['content']}")
    print(f"用户请求: {messages[1]['content']}")
    print("\n等待API响应...")

    return call_model(messages)



def reverse_prompt():
    """反向提示：给出结果，推断原因或过程"""
    prompt = f"""
以下是一个航空航天软件测试的完整测试报告：

示例需求：当软件收到的飞行速度在正常范围[xx，yy]之间时，设置zz信号显示绿色；当飞行速度在正常范围外时，设置zz信号显示红色。
示例输出：
测试项描述：
    A：通过模拟设置不同飞行速度并观察zz信号，验证aa软件是否给出bb设备正常工作的信号。
    B：...
测试方法：
    A1：在xx设备上设置正常范围内的飞行速度，并观察zz信号是否显示绿色，验证aa软件正确给出了xx设备正常工作信号；
    A2：在xx设备上设置异常的飞行速度，并观察zz信号是否显示红色，验证aa软件正确给出了xx设备无法正常工作的信号。
    B1：...
充分性要求：
    考察了本需求项的全部功能：飞行速度在正常范围和不在正常范围时，zz信号的颜色显示。
通过准则：
    A1：飞行速度在正常范围内时，zz信号显示绿色；
    A2：飞行速度在正常范围外时，zz信号显示红色。
    B1：...

基于以上测试执行记录，请你：
1. 首先推断出被测试的原始需求应该是什么
2. 然后基于你推断出的需求，按照标准格式重新整理输出：
   - 测试项描述
   - 测试方法
   - 充分性要求
   - 通过准则

现在，实际的需求是：{requirement}
请基于这个需求，结合上述测试执行记录的启发，输出标准格式的测试分析。
注意：不要使用md格式，直接用txt换行文本发给我即可。
"""

    messages = [
        {"role": "user", "content": prompt}
    ]

    print("反向提示内容:")
    print(prompt[:500] + "..." if len(prompt) > 500 else prompt)
    print("\n等待API响应...")

    return call_model(messages)
# =====================================================

def main():
    """
    Demo4主函数：演示角色提示、反向提示技术
    用于根据需求生成测试用例的智能化测试演示
    """
    print("=" * 80)
    print("Demo4: 角色提示、反向提示 - 智能化测试用例生成演示")
    print("=" * 80)
    print("解决测试问题：根据一段需求生成测试用例")
    print("智能化技术：提示工程")
    print("=" * 80)

    while True:
        print("\n请选择演示类型：")
        print("1. 角色提示（Role-based Prompting）")
        print("2. 反向提示（Reverse Prompting）")
        print("3. 对比两种方法的效果")
        print("4. 查看当前测试需求")
        print("5. 退出")

        choice = input("\n请输入选择 (1-5): ").strip()

        if choice == '1':
            print("\n" + "="*60)
            print("角色提示演示")
            print("="*60)
            print("特点：为AI分配专业角色身份，利用角色专业知识")
            print("优点：输出更专业、更符合领域特点")
            print("应用：让AI扮演资深测试工程师角色")
            print("-"*60)

            try:
                result = role_based_prompt()
                print("\n【角色提示结果】:")
                print(result)
                print("\n【分析】:")
                print("- 专业术语使用更准确")
                print("- 考虑了航空航天领域的安全要求")
                print("- 测试方案更全面和系统化")
            except Exception as e:
                print(f"执行出错: {e}")

        elif choice == '2':
            print("\n" + "="*60)
            print("反向提示演示")
            print("="*60)
            print("特点：从结果推导过程，通过已知结果引导思考")
            print("优点：帮助AI理解期望的输出格式和质量")
            print("应用：通过测试执行记录反推测试设计思路")
            print("-"*60)

            try:
                result = reverse_prompt()
                print("\n【反向提示结果】:")
                print(result)
                print("\n【分析】:")
                print("- 通过测试记录启发了测试设计思路")
                print("- 输出格式更规范化")
                print("- 测试覆盖更全面")
            except Exception as e:
                print(f"执行出错: {e}")

        elif choice == '3':
            print("\n" + "="*60)
            print("对比分析：角色提示 vs 反向提示")
            print("="*60)

            print("正在执行角色提示...")
            try:
                role_result = role_based_prompt()
                print("\n【角色提示结果】:")
                print(role_result[:500] + "..." if len(role_result) > 500 else role_result) # pyright: ignore[reportArgumentType, reportOptionalSubscript]
            except Exception as e:
                print(f"角色提示执行出错: {e}")
                role_result = "执行失败"

            print("\n" + "-"*40)
            print("正在执行反向提示...")
            try:
                reverse_result = reverse_prompt()
                print("\n【反向提示结果】:")
                print(reverse_result[:500] + "..." if len(reverse_result) > 500 else reverse_result) # pyright: ignore[reportArgumentType, reportOptionalSubscript]
            except Exception as e:
                print(f"反向提示执行出错: {e}")
                reverse_result = "执行失败"

            print("\n" + "="*60)
            print("对比总结：")
            print("1. 专业性：角色提示更专业，反向提示更实用")
            print("2. 创新性：角色提示更有创造力，反向提示更规范")
            print("3. 适用性：角色提示适合专业领域，反向提示适合格式化任务")
            print("4. 效果：两种方法可以结合使用，效果更佳")
            print("="*60)

        elif choice == '4':
            print("\n" + "="*60)
            print("当前测试需求")
            print("="*60)
            print(requirement)
            print("="*60)

        elif choice == '5':
            print("\n感谢使用Demo4演示！")
            break
        else:
            print("\n无效选择，请重新输入！")

if __name__ == "__main__":
    main()
