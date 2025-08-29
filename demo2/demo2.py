#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
需求规格化转换器——基于NLP的需求标准化工具主程序
将自然语言需求描述转换为规格化的Gherkin格式需求描述
整合三种NLP技术方案，提供统一的入口和交互界面
"""

# ==================== API 配置区域 ====================
"""
    魔塔大模型API申请（每天免费2000次）
    1. 魔塔社区注册账号 www.modelscope.cn/home
    2. 申请大模型API www.modelscope.cn/my/myaccesstoken
    3. 查看所有开源模型并使用 www.modelscope.cn/models
"""
# 如需使用方案C（LLM API），请在此处配置API密钥
API_KEY = ""        # 请替换为您的 API
MODEL = "deepseek-ai/DeepSeek-V3"                       # DeepSeek-R1 有链式思维

# 测试需求
myrequirement = """
用户在登录页面输入正确的用户名和密码，点击登录按钮后，应跳转到首页。
如果用户名错误，则提示"用户名不存在"。
如果密码错误，则提示"密码错误"。
    """
# =====================================================

import os
import sys
from src.rule_based import RuleBasedGenerator, test_rule_based
from src.huggingface_based import HuggingFaceGenerator, test_huggingface_based
from src.llm_api_based import LLMAPIGenerator, test_llm_api_based

def show_welcome():
    """显示欢迎信息"""
    print("🚀 需求规格化转换器——基于NLP的需求标准化工具")
    print("=" * 60)
    print("💡 功能：将自然语言需求转换为规格化的Gherkin格式需求描述")
    print("💡 提示：如需使用方案C（LLM API），请在代码开头配置魔塔大模型API密钥")
    print("🔗 魔塔社区：www.modelscope.cn/home （每天免费2000次调用）")
    print()


def show_menu():
    """显示主菜单"""
    print("请选择要使用的方案:")
    print()
    print("1. 方案A：基于规则 + 关键词匹配")
    print("   - 适合初学者，无需额外依赖")
    print()
    print("2. 方案B：基于预训练模型 + Hugging Face")
    print("   - 适合进阶用户，需要安装transformers")
    print()
    print("3. 方案C：基于魔塔大模型API")
    print("   - 效果最好，使用DeepSeek-V3模型，每天免费2000次")
    print()
    print("4. 对比所有方案")
    print("0. 退出")
    print()


def run_method_a():
    """运行方案A"""
    print("\n" + "="*60)
    return test_rule_based(myrequirement)


def run_method_b():
    """运行方案B"""
    print("\n" + "="*60)
    return test_huggingface_based(myrequirement)


def run_method_c():
    """运行方案C"""
    print("\n" + "="*60)
    print("🔧 方案C：基于大语言模型API")
    print("=" * 50)

    # 使用配置的API密钥
    if API_KEY:
        print("✅ 使用配置的API密钥")
        generator = LLMAPIGenerator(api_key=API_KEY, model=MODEL)
    else:
        print("💡 未配置API密钥，请在代码开头设置API_KEY")
        api_key = input("或者现在输入API密钥 (留空则使用规则方法): ").strip()
        generator = LLMAPIGenerator(api_key=api_key if api_key else None, model=MODEL)

    # 测试需求
    requirement = myrequirement.strip()

    print(f"📝 输入需求:\n{requirement}")
    print("\n🔄 正在生成测试用例...")

    # 生成测试用例
    feature = generator.generate(requirement)

    # 输出结果
    print("\n📊 生成结果:")
    print("-" * 30)
    gherkin_output = generator.format_gherkin(feature)
    print(gherkin_output)

    return gherkin_output


def compare_all_methods():
    """对比所有方案"""
    print("\n🔍 对比所有方案")
    print("=" * 60)

    # 测试需求
    requirement = myrequirement.strip()

    print(f"📝 统一测试需求:\n{requirement}")

    methods = [
        ("方案A：基于规则匹配", lambda: RuleBasedGenerator()),
        ("方案B：基于预训练模型", lambda: HuggingFaceGenerator()),
    ]

    results = {}

    for method_name, generator_factory in methods:
        print(f"\n🔧 {method_name}")
        print("-" * 40)

        try:
            generator = generator_factory()
            feature = generator.generate(requirement)
            gherkin_output = generator.format_gherkin(feature)
            print(gherkin_output)
            results[method_name] = gherkin_output

        except Exception as e:
            print(f"❌ 方法失败: {e}")
            results[method_name] = None

    # 测试API方案
    print(f"\n🔧 方案C：基于大语言模型API")
    print("-" * 40)

    try:
        # 使用配置的API密钥或询问用户
        api_key = API_KEY
        if not api_key:
            print("💡 未配置API密钥")
            api_key = input("请输入魔塔大模型API密钥 (留空跳过): ").strip()

        if api_key:
            generator = LLMAPIGenerator(api_key=api_key, model=MODEL)
            feature = generator.generate(requirement)
            gherkin_output = generator.format_gherkin(feature)
            print(gherkin_output)
            results["方案C：基于大语言模型API"] = gherkin_output
        else:
            print("⏭️  跳过API方案测试")
            results["方案C：基于大语言模型API"] = None

    except Exception as e:
        print(f"❌ API方法失败: {e}")
        results["方案C：基于大语言模型API"] = None

    return results


# =====================================================
def main():
    """主函数"""
    show_welcome()

    while True:
        show_menu()

        try:
            choice = input("请选择 (0-5): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n👋 再见！")
            break

        if choice == "0":
            print("👋 再见！")
            break

        elif choice == "1":
            run_method_a()

        elif choice == "2":
            run_method_b()

        elif choice == "3":
            run_method_c()

        elif choice == "4":
            compare_all_methods()

        else:
            print("❌ 无效选择，请重新输入")

        # 询问是否继续
        print("\n" + "="*60)
        try:
            continue_choice = input("是否继续使用? (y/n): ").strip().lower()
            if continue_choice != 'y':
                print("👋 再见！")
                break
        except (EOFError, KeyboardInterrupt):
            print("\n👋 再见！")
            break


if __name__ == "__main__":
    main()
