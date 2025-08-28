#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
方案C：基于大语言模型API的测试用例生成器
最简单但需要网络连接，效果最好
需要安装：pip install openai
"""

import os
import time
import re
from typing import Optional
from dataclasses import dataclass
from openai import OpenAI
from src.rule_based import TestScenario, TestFeature, RuleBasedGenerator

"""
    魔塔大模型API申请（每天免费2000次）
    1. 魔塔社区注册账号 www.modelscope.cn/home
    2. 申请大模型API www.modelscope.cn/my/myaccesstoken
    3. 查看所有开源模型并使用 www.modelscope.cn/models
"""


def call_model(client, messages, model="deepseek-ai/DeepSeek-V3", temperature=0.7, max_tokens=9600):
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


class LLMAPIGenerator:
    """基于大语言模型API的测试用例生成器"""

    def __init__(self, api_key: Optional[str] = None, model: str = "deepseek-ai/DeepSeek-V3"):
        self.api_key = api_key
        self.model = model
        self.api_available = False
        self.client = None

        if api_key:
            try:
                self.client = OpenAI(
                    api_key=api_key,
                    base_url="https://api-inference.modelscope.cn/v1/"
                )
                self.api_available = True
                print("✅ 魔塔大模型API配置成功")

            except ImportError:
                print("⚠️  缺少openai库")
                print("💡 请先安装: pip install openai")
                self.api_available = False
            except Exception as e:
                print(f"⚠️  API配置失败: {e}")
                self.api_available = False
        else:
            print("💡 未提供API密钥，将使用规则方法")

    def call_llm_api(self, requirement: str) -> str:
        """调用LLM API"""
        if not self.api_available:
            return ""

        prompt = f"""
请将以下中文需求转换为Gherkin格式的测试用例：

需求描述：
{requirement}

请按照以下格式输出：
Feature: [功能名称]

  Scenario: [场景名称]
    Given [前置条件]
    When [操作步骤]
    Then [期望结果]

要求：
1. 识别所有可能的测试场景（正常流程和异常情况）
2. 使用中文描述
3. 确保Given-When-Then结构清晰
4. 覆盖边界条件和错误情况
"""

        try:
            print("🔄 正在调用魔塔大模型API...")
            messages = [
                {"role": "system", "content": "你是一个专业的软件测试工程师，擅长将需求转换为测试用例。"},
                {"role": "user", "content": prompt}
            ]

            response = call_model(
                client=self.client,
                messages=messages,
                model=self.model,
                temperature=0.3,
                max_tokens=1000
            )
            return response

        except Exception as e:
            print(f"❌ API调用失败: {e}")
            return ""

    def parse_llm_response(self, response: str) -> TestFeature:
        """解析LLM响应"""
        lines = response.strip().split('\n')
        feature_name = "LLM生成的功能测试"
        scenarios = []

        current_scenario = None
        current_given = ""
        current_when = ""
        current_then = ""

        for line in lines:
            line = line.strip()

            if line.startswith("Feature:"):
                feature_name = line.replace("Feature:", "").strip()

            elif line.startswith("Scenario:"):
                # 保存上一个场景
                if current_scenario:
                    scenarios.append(TestScenario(
                        name=current_scenario,
                        given=current_given,
                        when=current_when,
                        then=current_then
                    ))

                # 开始新场景
                current_scenario = line.replace("Scenario:", "").strip()
                current_given = ""
                current_when = ""
                current_then = ""

            elif line.startswith("Given"):
                current_given = line.replace("Given", "").strip()

            elif line.startswith("When"):
                current_when = line.replace("When", "").strip()

            elif line.startswith("Then"):
                current_then = line.replace("Then", "").strip()

        # 保存最后一个场景
        if current_scenario:
            scenarios.append(TestScenario(
                name=current_scenario,
                given=current_given,
                when=current_when,
                then=current_then
            ))

        return TestFeature(name=feature_name, scenarios=scenarios)

    def generate(self, requirement: str) -> TestFeature:
        """生成测试用例"""
        if not self.api_available:
            print("🔄 API不可用，回退到规则方法")
            fallback_generator = RuleBasedGenerator()
            return fallback_generator.generate(requirement)

        # 调用LLM API
        response = self.call_llm_api(requirement)

        if response:
            print("✅ API调用成功，正在解析响应...")
            return self.parse_llm_response(response)
        else:
            print("🔄 API调用失败，回退到规则方法")
            fallback_generator = RuleBasedGenerator()
            return fallback_generator.generate(requirement)

    def format_gherkin(self, feature: TestFeature) -> str:
        """格式化为Gherkin格式"""
        result = f"Feature: {feature.name}\n\n"

        for scenario in feature.scenarios:
            result += f"  Scenario: {scenario.name}\n"
            result += f"    Given {scenario.given}\n"
            result += f"    When {scenario.when}\n"
            result += f"    Then {scenario.then}\n\n"

        return result


def test_llm_api_based(requirement):
    """测试基于LLM API的生成器"""
    print("🔧 方案C：基于大语言模型API")
    print("=" * 50)

    # 提示用户输入API密钥
    print("💡 此方案需要OpenAI API密钥")
    try:
        api_key = input("请输入API密钥 (留空则使用规则方法): ").strip()
    except (EOFError, KeyboardInterrupt):
        print("\n🔄 未输入API密钥，使用规则方法")
        api_key = ""

    generator = LLMAPIGenerator(api_key=api_key if api_key else None)

    # 测试需求
    requirement = requirement.strip()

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


import sys
if __name__ == "__main__":
    if len(sys.argv) > 1:
        requirement = " ".join(sys.argv[1:])
        test_llm_api_based(requirement)
