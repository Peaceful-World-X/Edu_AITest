#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
方案B：基于预训练模型 + Hugging Face的测试用例生成器
适合进阶用户，使用中文NLP模型进行实体识别和语义理解
需要安装：pip install transformers torch
"""

import re,os
import sys
from typing import List, Dict, Any
from dataclasses import dataclass
from src.rule_based import TestScenario, TestFeature, RuleBasedGenerator


class HuggingFaceGenerator:
    """基于预训练模型的测试用例生成器"""

    def __init__(self):
        try:
            from transformers import pipeline, AutoTokenizer, AutoModelForTokenClassification

            print("🔄 正在加载本地中文NER模型...")
            # 严格使用本地的bert-base-chinese-ner模型
            model_path = os.path.join(os.path.dirname(__file__), "bert-base-chinese-ner")
            self.tokenizer = AutoTokenizer.from_pretrained(model_path, local_files_only=True)
            self.model = AutoModelForTokenClassification.from_pretrained(model_path, local_files_only=True)
            self.ner_pipeline = pipeline("ner",model=self.model,tokenizer=self.tokenizer,aggregation_strategy="simple") # type: ignore
            print("✅ 本地bert-base-chinese-ner模型加载成功")

        except ImportError as e:
            print("❌ 缺少transformers库")
            print("💡 请先安装: pip install transformers torch")
            raise ImportError("缺少必要的transformers库，无法加载bert-base-chinese-ner模型") from e
        except Exception as e:
            print(f"❌ 本地bert-base-chinese-ner模型加载失败: {e}")
            print("💡 请确保本地存在bert-base-chinese-ner模型文件夹")
            raise RuntimeError(f"无法加载本地bert-base-chinese-ner模型: {e}") from e

    def extract_entities_with_ner(self, text: str) -> Dict[str, List[str]]:
        """使用NER模型提取实体"""
        try:
            print(f"🔍 正在分析文本: {text[:50]}...")
            entities = self.ner_pipeline(text)

            # 按类型分组实体
            grouped_entities = {}
            for entity in entities:
                entity_type = entity['entity_group']
                entity_text = entity['word']

                if entity_type not in grouped_entities:
                    grouped_entities[entity_type] = []
                grouped_entities[entity_type].append(entity_text)

            return grouped_entities

        except Exception as e:
            print(f"❌ NER提取失败: {e}")
            raise RuntimeError(f"使用bert-base-chinese-ner模型进行实体提取失败: {e}") from e

    def enhance_scenarios_with_ner(self, scenarios: List[TestScenario], entities: Dict[str, List[str]]) -> List[TestScenario]:
        """使用NER结果增强测试场景"""
        enhanced_scenarios = []

        for scenario in scenarios:
            # 基于实体信息增强场景描述
            enhanced_name = f"[AI增强] {scenario.name}"

            # 如果提取到了实体，可以在描述中加入更多细节
            enhanced_given = scenario.given
            enhanced_when = scenario.when
            enhanced_then = scenario.then

            # 根据提取的实体类型添加更多上下文
            if entities:
                print(f"🎯 为场景 '{scenario.name}' 发现实体: {entities}")

                # 可以根据实体类型进一步优化描述
                if 'PER' in entities:  # 人名
                    enhanced_given += f" (涉及用户: {', '.join(entities['PER'])})"

                if 'ORG' in entities:  # 组织机构
                    enhanced_given += f" (涉及机构: {', '.join(entities['ORG'])})"

            enhanced_scenarios.append(TestScenario(
                name=enhanced_name,
                given=enhanced_given,
                when=enhanced_when,
                then=enhanced_then
            ))

        return enhanced_scenarios

    def generate(self, requirement: str) -> TestFeature:
        """生成测试用例"""
        # 使用NER提取实体
        entities = self.extract_entities_with_ner(requirement)
        print(f"🔍 提取的实体: {entities}")

        # 首先使用规则方法生成基础测试用例
        rule_generator = RuleBasedGenerator()
        base_feature = rule_generator.generate(requirement)

        # 使用NER结果增强测试场景
        enhanced_scenarios = self.enhance_scenarios_with_ner(base_feature.scenarios, entities)

        return TestFeature(name=f"[AI增强] {base_feature.name}", scenarios=enhanced_scenarios)

    def format_gherkin(self, feature: TestFeature) -> str:
        """格式化为Gherkin格式"""
        result = f"Feature: {feature.name}\n\n"

        for scenario in feature.scenarios:
            result += f"  Scenario: {scenario.name}\n"
            result += f"    Given {scenario.given}\n"
            result += f"    When {scenario.when}\n"
            result += f"    Then {scenario.then}\n\n"

        return result


def test_huggingface_based(requirement):
    """测试基于预训练模型的生成器"""
    print("🔧 方案B：基于预训练模型 + Hugging Face")
    print("=" * 50)

    generator = HuggingFaceGenerator()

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


if __name__ == "__main__":
    if len(sys.argv) > 1:
        requirement = " ".join(sys.argv[1:])
        test_huggingface_based(requirement)
