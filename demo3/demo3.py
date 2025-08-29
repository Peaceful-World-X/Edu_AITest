from client import call_model

requirement = """
测试项名称：飞机自动着陆系统功能测试
测试项标识：ALS-GN01
需求描述：当飞机高度低于500英尺且下降率超过1000英尺/分钟时，系统应自动触发下降率警告，将警告灯设置为红色闪烁状态，并发出连续警告音；当下降率恢复到安全范围（小于800英尺/分钟）后，警告灯恢复为绿色常亮，警告音停止。
"""


def zero_shot_prompt():
    """Zero-shot提示：只提供任务描述，不提供示例"""

    prompt = f"""
请根据以下航空航天软件需求，直接生成相应的测试项描述、测试方法、充分性要求和通过准则：
需求：{requirement}
注意：不要使用md格式，直接用txt换行文本发给我即可。
"""
    messages = [
        {"role": "user",
         "content": prompt}
    ]

    print("Zero-shot提示内容:")
    print(prompt)
    print("\n等待API响应...")

    return call_model(messages)



def few_shot_prompt():
    """Few-shot提示：提供任务描述和1-2个示例"""
    prompt = f"""
以下是一个测试需求分析的示例：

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

现在请根据以下航空航天软件需求，直接生成相应的测试项描述、测试方法、充分性要求和通过准则：
需求：{requirement}
注意：不要使用md格式，直接用txt换行文本发给我即可。
"""

    messages = [
        {"role": "user", "content": prompt}
    ]
    print("Few-shot提示内容:")
    print(prompt[:500] + "..." if len(prompt) > 500 else prompt)  # 只打印部分内容避免太长
    print("\n等待API响应...")

    return call_model(messages)
# =====================================================

def main():
    """
    Demo3主函数：演示无案例、少案例提示技术
    用于根据需求生成测试用例的智能化测试演示
    """
    print("=" * 80)
    print("Demo3: 无案例、少案例提示 - 智能化测试用例生成演示")
    print("=" * 80)
    print("解决测试问题：根据一段需求生成测试用例")
    print("智能化技术：提示工程")
    print("=" * 80)

    while True:
        print("\n请选择演示类型：")
        print("1. Zero-shot提示（无案例提示）")
        print("2. Few-shot提示（少案例提示）")
        print("3. 对比两种方法的效果")
        print("4. 退出")

        choice = input("\n请输入选择 (1-4): ").strip()

        if choice == '1':
            print("\n" + "="*60)
            print("Zero-shot提示演示")
            print("="*60)
            print("特点：直接给出任务描述，不提供示例")
            print("优点：简单直接，适用于模型已有相关知识的场景")
            print("缺点：可能输出格式不统一，质量依赖模型能力")
            print("-"*60)

            try:
                result = zero_shot_prompt()
                print("\n【Zero-shot提示结果】:")
                print(result)
            except Exception as e:
                print(f"执行出错: {e}")

        elif choice == '2':
            print("\n" + "="*60)
            print("Few-shot提示演示")
            print("="*60)
            print("特点：提供1-2个示例，引导模型按照期望格式输出")
            print("优点：输出格式更统一，质量更稳定")
            print("缺点：需要精心设计示例，提示长度增加")
            print("-"*60)

            try:
                result = few_shot_prompt()
                print("\n【Few-shot提示结果】:")
                print(result)
            except Exception as e:
                print(f"执行出错: {e}")

        elif choice == '3':
            print("\n" + "="*60)
            print("对比分析：Zero-shot vs Few-shot")
            print("="*60)

            print("正在执行Zero-shot提示...")
            try:
                zero_result = zero_shot_prompt()
                print("\n【Zero-shot结果】:")
                print(zero_result)
            except Exception as e:
                print(f"Zero-shot执行出错: {e}")
                zero_result = "执行失败"

            print("\n" + "-"*40)
            print("正在执行Few-shot提示...")
            try:
                few_result = few_shot_prompt()
                print("\n【Few-shot结果】:")
                print(few_result)
            except Exception as e:
                print(f"Few-shot执行出错: {e}")
                few_result = "执行失败"

            print("\n" + "="*60)
            print("对比总结：")
            print("1. 格式规范性：Few-shot通常更规范统一")
            print("2. 内容完整性：Few-shot通过示例引导更全面")
            print("3. 执行效率：Zero-shot更简洁快速")
            print("4. 适用场景：Few-shot适合格式要求严格的任务")
            print("="*60)

        elif choice == '4':
            print("\n感谢使用Demo3演示！")
            break
        else:
            print("\n无效选择，请重新输入！")

if __name__ == "__main__":
    main()
