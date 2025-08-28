#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
方案A：基于规则 + 关键词匹配的测试用例生成器
适合初学者，无需额外依赖，使用正则表达式进行模式匹配
"""

import re
from typing import List, Dict, Any, Optional
from dataclasses import dataclass


@dataclass
class TestScenario:
    """测试场景数据结构"""
    name: str
    given: str
    when: str
    then: str


@dataclass
class TestFeature:
    """测试功能数据结构"""
    name: str
    scenarios: List[TestScenario]


class RuleBasedGenerator:
    """基于规则的测试用例生成器"""

    def __init__(self):
        # 定义关键词模式
        self.condition_patterns = [
            r'如果(.+?)，则(.+?)。',
            r'当(.+?)时，(.+?)。',
            r'若(.+?)，则(.+?)。'
        ]

        self.main_flow_patterns = [
            r'用户(.+?)，(.+?)后，应(.+?)。',
            r'(.+?)，点击(.+?)后，应(.+?)。',
            r'在(.+?)页面(.+?)，应(.+?)。'
        ]

        # 实体提取模式
        self.entity_patterns = {
            'page': r'在(.+?)页面',
            'action': r'点击(.+?)按钮',
            'input': r'输入(.+?)的(.+?)',
            'result': r'应(.+)',
            'error': r'提示"(.+?)"'
        }

    def extract_entities(self, text: str) -> Dict[str, Any]:
        """提取实体信息"""
        entities = {}

        for entity_type, pattern in self.entity_patterns.items():
            matches = re.findall(pattern, text)
            if matches:
                entities[entity_type] = matches

        return entities

    def parse_main_flow(self, text: str) -> Optional[TestScenario]:
        """解析主流程"""
        for pattern in self.main_flow_patterns:
            match = re.search(pattern, text)
            if match:
                groups = match.groups()

                # 提取页面信息
                page_match = re.search(r'在(.+?)页面', text)
                page = page_match.group(1) if page_match else "系统"

                # 提取操作信息
                action_parts = []
                if len(groups) >= 2:
                    action_parts.extend(groups[:-1])

                # 提取期望结果
                expected = groups[-1] if groups else "执行成功"

                return TestScenario(
                    name="正常流程",
                    given=f"用户在{page}页面",
                    when="".join(action_parts),
                    then=expected
                )

        return None

    def parse_conditions(self, text: str) -> List[TestScenario]:
        """解析条件分支"""
        scenarios = []

        for pattern in self.condition_patterns:
            matches = re.findall(pattern, text)
            for condition, result in matches:
                # 清理条件和结果文本
                condition = condition.strip()
                result = result.strip()

                # 生成场景名称
                scenario_name = f"异常情况-{condition}"

                # 提取页面信息
                page_match = re.search(r'在(.+?)页面', text)
                page = page_match.group(1) if page_match else "系统"

                scenarios.append(TestScenario(
                    name=scenario_name,
                    given=f"用户在{page}页面",
                    when=f"当{condition}时",
                    then=result
                ))

        return scenarios

    def generate(self, requirement: str) -> TestFeature:
        """生成测试用例"""
        # 分割需求文本为句子
        sentences = re.split(r'[。！？]', requirement)
        sentences = [s.strip() for s in sentences if s.strip()]

        # 提取功能名称
        feature_name = "功能测试"
        if "登录" in requirement:
            feature_name = "用户登录功能"
        elif "注册" in requirement:
            feature_name = "用户注册功能"
        elif "搜索" in requirement:
            feature_name = "搜索功能"

        scenarios = []

        # 解析主流程
        main_scenario = self.parse_main_flow(requirement)
        if main_scenario:
            scenarios.append(main_scenario)

        # 解析条件分支
        condition_scenarios = self.parse_conditions(requirement)
        scenarios.extend(condition_scenarios)

        return TestFeature(name=feature_name, scenarios=scenarios)

    def format_gherkin(self, feature: TestFeature) -> str:
        """格式化为Gherkin格式"""
        result = f"Feature: {feature.name}\n\n"

        for scenario in feature.scenarios:
            result += f"  Scenario: {scenario.name}\n"
            result += f"    Given {scenario.given}\n"
            result += f"    When {scenario.when}\n"
            result += f"    Then {scenario.then}\n\n"

        return result


def test_rule_based(requirement):
    """测试基于规则的生成器"""
    print("🔧 方案A：基于规则 + 关键词匹配")
    print("=" * 50)

    generator = RuleBasedGenerator()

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
        test_rule_based(requirement)
