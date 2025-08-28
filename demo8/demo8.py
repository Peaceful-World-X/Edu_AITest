#!/usr/bin/env python3
# -*- coding: utf-8 -*-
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

"""
Demo8 - 知识图谱嵌入与RAG演示
演示如何构建测试知识图谱，进行向量嵌入，并实现RAG检索增强生成
"""

import os
import warnings
import numpy as np
from typing import List, Dict, Tuple, Any
import math

# 设置环境变量，避免依赖冲突
os.environ["CUDA_VISIBLE_DEVICES"] = "-1"  # 禁用 GPU
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"   # 禁用 TensorFlow 日志
os.environ["TOKENIZERS_PARALLELISM"] = "false"  # 禁用tokenizers并行处理

# 忽略警告
warnings.filterwarnings("ignore")

import torch
import torch.nn as nn
import torch.optim as optim

# =====================================================
# 知识图谱相关类定义
# =====================================================

class TestKnowledgeGraph:
    """测试领域知识图谱"""

    def __init__(self):
        self.entities = {}  # 实体字典
        self.relations = {}  # 关系字典
        self.triples = []  # 三元组列表
        self.entity_embeddings = {}  # 实体嵌入
        self.relation_embeddings = {}  # 关系嵌入

    def add_entity(self, entity_id: str, entity_type: str, properties: Dict[str, Any]):
        """添加实体到知识图谱"""
        self.entities[entity_id] = {
            'type': entity_type,
            'properties': properties
        }

    def add_relation(self, relation_id: str, relation_type: str, description: str):
        """添加关系到知识图谱"""
        self.relations[relation_id] = {
            'type': relation_type,
            'description': description
        }

    def add_triple(self, head: str, relation: str, tail: str):
        """添加三元组到知识图谱"""
        self.triples.append((head, relation, tail))

    def build_test_knowledge_base(self):
        """构建测试领域知识库"""
        # 添加测试相关实体
        self.add_entity("unit_test", "test_type", {
            "name": "单元测试",
            "description": "对软件中的最小可测试单元进行检查和验证",
            "scope": "函数级别",
            "tools": ["JUnit", "pytest", "Google Test"]
        })

        self.add_entity("integration_test", "test_type", {
            "name": "集成测试",
            "description": "测试多个模块组合后的功能",
            "scope": "模块级别",
            "tools": ["TestNG", "Postman", "SoapUI"]
        })

        self.add_entity("boundary_testing", "test_method", {
            "name": "边界值测试",
            "description": "测试输入域边界上的值",
            "principle": "边界值分析法",
            "examples": ["最小值", "最大值", "边界值±1"]
        })

        self.add_entity("equivalence_testing", "test_method", {
            "name": "等价类测试",
            "description": "将输入域划分为等价类进行测试",
            "principle": "等价类划分法",
            "types": ["有效等价类", "无效等价类"]
        })

        self.add_entity("c_language", "programming_language", {
            "name": "C语言",
            "paradigm": "过程式编程",
            "common_bugs": ["内存泄漏", "数组越界", "空指针引用"],
            "test_tools": ["CUnit", "Check", "Unity"]
        })

        # 添加缺陷类型实体
        self.add_entity("array_overflow", "defect_type", {
            "name": "数组越界",
            "description": "访问数组边界之外的内存位置",
            "severity": "高危",
            "detection_methods": ["边界值测试", "静态分析"]
        })

        # 添加关系
        self.add_relation("uses_method", "methodology", "测试类型使用测试方法")
        self.add_relation("applies_to", "application", "测试方法适用于编程语言")
        self.add_relation("detects_bug", "detection", "测试方法检测缺陷类型")
        self.add_relation("requires_tool", "tooling", "测试类型需要工具支持")

        # 添加三元组关系
        self.add_triple("unit_test", "uses_method", "boundary_testing")
        self.add_triple("unit_test", "uses_method", "equivalence_testing")
        self.add_triple("boundary_testing", "applies_to", "c_language")
        self.add_triple("equivalence_testing", "applies_to", "c_language")
        self.add_triple("boundary_testing", "detects_bug", "array_overflow")
        self.add_triple("integration_test", "applies_to", "c_language")

        print("✅ 测试知识图谱构建完成")
        print(f"   实体数量: {len(self.entities)}")
        print(f"   关系数量: {len(self.relations)}")
        print(f"   三元组数量: {len(self.triples)}")


class VectorEmbedding:
    """向量嵌入处理类"""

    def __init__(self, embedding_dim: int = 128):
        self.embedding_dim = embedding_dim
        self.entity_vectors = {}
        self.text_vectors = {}

    def create_entity_embedding(self, entity_id: str, entity_data: Dict) -> List[float]:
        """为实体创建向量嵌入"""
        # 简化的嵌入方法：基于实体属性生成向量
        vector = [0.0] * self.embedding_dim

        # 基于实体类型设置基础向量
        type_mapping = {
            "test_type": 0.8,
            "test_method": 0.6,
            "programming_language": 0.4,
            "tool": 0.2
        }

        base_value = type_mapping.get(entity_data.get('type', ''), 0.1)

        # 使用简单的哈希方法生成向量
        entity_hash = hash(entity_id) % self.embedding_dim
        for i in range(self.embedding_dim):
            vector[i] = base_value * math.sin((entity_hash + i) * 0.1)

        self.entity_vectors[entity_id] = vector
        return vector

    def create_text_embedding(self, text: str) -> List[float]:
        """为文本创建向量嵌入"""
        # 简化的文本嵌入：基于词频和位置
        words = text.lower().split()
        vector = [0.0] * self.embedding_dim

        for i, word in enumerate(words):
            word_hash = hash(word) % self.embedding_dim
            weight = 1.0 / (i + 1)  # 位置权重
            for j in range(self.embedding_dim):
                vector[j] += weight * math.cos((word_hash + j) * 0.1)

        # 归一化
        norm = math.sqrt(sum(x*x for x in vector))
        if norm > 0:
            vector = [x/norm for x in vector]

        return vector

    def cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """计算余弦相似度"""
        dot_product = sum(a*b for a, b in zip(vec1, vec2))
        norm1 = math.sqrt(sum(a*a for a in vec1))
        norm2 = math.sqrt(sum(b*b for b in vec2))

        if norm1 == 0 or norm2 == 0:
            return 0.0
        return dot_product / (norm1 * norm2)


class RAGSystem:
    """检索增强生成系统"""

    def __init__(self, knowledge_graph: TestKnowledgeGraph, embedding_system: VectorEmbedding):
        self.kg = knowledge_graph
        self.embedding = embedding_system
        self.knowledge_base = []  # 知识库文档
        self.document_embeddings = {}  # 文档嵌入

    def build_knowledge_base(self):
        """构建测试领域知识库"""
        # 测试用例设计知识
        test_design_knowledge = [
            {
                "id": "test_design_001",
                "title": "边界值测试设计原则",
                "content": "边界值测试是一种黑盒测试技术，重点测试输入域边界上的值。包括最小值、最大值、略小于最小值、略大于最大值等。对于C语言函数，特别要注意数组边界、整数溢出等问题。",
                "keywords": ["边界值", "黑盒测试", "输入域", "数组边界", "整数溢出"],
                "category": "test_method"
            },
            {
                "id": "test_design_002",
                "title": "等价类划分测试方法",
                "content": "等价类划分是将输入域划分为若干等价类，从每个等价类中选取代表性数据进行测试。分为有效等价类和无效等价类。有效等价类验证程序正确功能，无效等价类验证程序错误处理。",
                "keywords": ["等价类", "有效等价类", "无效等价类", "代表性数据"],
                "category": "test_method"
            },
            {
                "id": "test_design_003",
                "title": "C语言常见缺陷模式",
                "content": "C语言常见缺陷包括：1)数组越界访问 2)空指针引用 3)内存泄漏 4)整数溢出 5)未初始化变量使用 6)悬空指针。测试用例设计时应重点覆盖这些缺陷模式。",
                "keywords": ["数组越界", "空指针", "内存泄漏", "整数溢出", "未初始化变量"],
                "category": "defect_pattern"
            },
            {
                "id": "test_design_004",
                "title": "递归函数测试策略",
                "content": "递归函数测试需要特别关注：1)递归终止条件 2)递归深度限制 3)栈溢出风险 4)递归逻辑正确性。设计测试用例时应包括基础情况、递归情况和边界情况。",
                "keywords": ["递归函数", "终止条件", "栈溢出", "递归深度"],
                "category": "test_strategy"
            },
            {
                "id": "test_design_005",
                "title": "测试覆盖率要求",
                "content": "测试覆盖率包括：1)需求覆盖-确保所有需求都有对应测试 2)结构覆盖-包括语句覆盖、分支覆盖、路径覆盖 3)缺陷覆盖-能够检测潜在的代码缺陷。高质量测试应达到多维度覆盖。",
                "keywords": ["需求覆盖", "结构覆盖", "缺陷覆盖", "语句覆盖", "分支覆盖"],
                "category": "coverage_requirement"
            }
        ]

        self.knowledge_base = test_design_knowledge

        # 为每个文档创建嵌入
        for doc in self.knowledge_base:
            doc_text = f"{doc['title']} {doc['content']} {' '.join(doc['keywords'])}"
            doc_embedding = self.embedding.create_text_embedding(doc_text)
            self.document_embeddings[doc['id']] = doc_embedding

        print("✅ 测试知识库构建完成")
        print(f"   知识文档数量: {len(self.knowledge_base)}")

    def retrieve_relevant_knowledge(self, query: str, top_k: int = 3) -> List[Dict]:
        """检索相关知识"""
        query_embedding = self.embedding.create_text_embedding(query)

        # 计算查询与所有文档的相似度
        similarities = []
        for doc in self.knowledge_base:
            doc_embedding = self.document_embeddings[doc['id']]
            similarity = self.embedding.cosine_similarity(query_embedding, doc_embedding)
            similarities.append((similarity, doc))

        # 按相似度排序，返回top_k个最相关的文档
        similarities.sort(key=lambda x: x[0], reverse=True)
        return [doc for _, doc in similarities[:top_k]]

    def generate_enhanced_response(self, query: str, retrieved_docs: List[Dict]) -> str:
        """基于检索到的知识生成增强回答"""
        # 构建增强的提示词
        context = "\n".join([
            f"【{doc['title']}】: {doc['content']}"
            for doc in retrieved_docs
        ])

        enhanced_prompt = f"""
基于以下测试领域知识，回答用户问题：

=== 相关知识 ===
{context}

=== 用户问题 ===
{query}

=== 回答要求 ===
请结合上述知识，提供专业的测试用例设计建议，包括：
1. 适用的测试方法
2. 具体的测试用例设计
3. 需要注意的缺陷模式
4. 推荐的测试工具
"""
        return enhanced_prompt



def demo_rag_pipeline():
    """演示完整的RAG流程"""
    # 步骤1：构建测试知识图谱
    print("🔧 步骤1：构建测试领域知识图谱")
    print("-" * 50)
    kg = TestKnowledgeGraph()
    kg.build_test_knowledge_base()

    # 步骤2：初始化向量嵌入系统
    print("\n🔧 步骤2：初始化向量嵌入系统")
    print("-" * 50)
    embedding_system = VectorEmbedding(embedding_dim=128)

    # 为知识图谱中的实体创建嵌入
    print("正在为实体创建向量嵌入...")
    for entity_id, entity_data in kg.entities.items():
        embedding = embedding_system.create_entity_embedding(entity_id, entity_data)
        print(f"  ✓ {entity_id}: 嵌入维度 {len(embedding)}")

    # 步骤3：构建RAG系统
    print("\n🔧 步骤3：构建RAG检索增强生成系统")
    print("-" * 50)
    rag_system = RAGSystem(kg, embedding_system)
    rag_system.build_knowledge_base()

    return kg, embedding_system, rag_system

def demo_knowledge_retrieval(rag_system: RAGSystem):
    """演示知识检索过程"""
    print("\n🔍 知识检索演示")
    print("-" * 40)

    # 测试查询示例
    test_queries = [
        "如何为C语言的递归函数设计测试用例？",
        "边界值测试应该如何设计？",
        "单元测试需要覆盖哪些方面？",
        "如何检测数组越界的缺陷？"
    ]

    for i, query in enumerate(test_queries, 1):
        print(f"\n📝 查询{i}: {query}")

        # 检索相关知识
        relevant_docs = rag_system.retrieve_relevant_knowledge(query, top_k=2)

        print("📚 检索结果:")
        for j, doc in enumerate(relevant_docs, 1):
            print(f"  {j}. 【{doc['title']}】")
            print(f"     关键词: {', '.join(doc['keywords'])}")

        # 生成增强提示
        enhanced_prompt = rag_system.generate_enhanced_response(query, relevant_docs)
        print(f"💡 增强提示词: {len(enhanced_prompt)} 字符")

        if i < len(test_queries):
            print("-" * 40)

def demo_embedding_similarity():
    """演示嵌入相似度计算"""
    print("\n� 嵌入相似度分析")
    print("-" * 40)

    embedding_system = VectorEmbedding(embedding_dim=128)

    # 测试文本
    test_texts = [
        "单元测试边界值分析",
        "集成测试功能验证",
        "边界值测试方法",
        "C语言数组越界检测"
    ]

    # 创建文本嵌入
    print("正在计算文本嵌入...")
    text_embeddings = {}
    for text in test_texts:
        embedding = embedding_system.create_text_embedding(text)
        text_embeddings[text] = embedding

    print("\n📊 文本相似度矩阵:")
    print("-" * 60)

    # 打印表头
    header = "文本".ljust(20) + " | " + " | ".join([f"{i+1:>5}" for i in range(len(test_texts))])
    print(header)
    print("-" * 60)

    # 计算相似度矩阵
    for i, text1 in enumerate(test_texts):
        similarities = []
        for text2 in test_texts:
            sim = embedding_system.cosine_similarity(
                text_embeddings[text1],
                text_embeddings[text2]
            )
            similarities.append(f"{sim:5.3f}")

        row = f"{i+1}. {test_texts[i][:15]:15} | {' | '.join(similarities)}"
        print(row)

    print("-" * 60)
    print("💡 相似度解读: 1.0=相同, 0.8+=高相关, 0.5+=中相关, 0.3+=低相关")

    # 显示文本列表
    print("\n📝 文本列表:")
    for i, text in enumerate(test_texts, 1):
        print(f"  {i}. {text}")

def demo_interactive_rag():
    """交互式RAG演示"""
    print("=" * 80)
    print("知识图谱嵌入与RAG演示")
    print("=" * 80)
    print("解决测试问题：基于知识图谱的智能测试用例生成")
    print("智能化技术：知识图谱嵌入 + RAG检索增强生成")
    print("=" * 80)

    # 构建系统
    print("\n正在初始化RAG系统...")
    kg, embedding_system, rag_system = demo_rag_pipeline()

    while True:
        print("\n" + "="*60)
        print("🤖 RAG智能测试助手")
        print("="*60)
        print("请选择演示类型：")
        print("1. 预设查询演示")
        print("2. 自定义查询")
        print("3. 知识图谱浏览")
        print("4. 嵌入相似度分析")
        print("5. 退出")

        try:
            choice = input("\n请输入选择 (1-5): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n\n感谢使用RAG演示系统！")
            break

        if not choice:
            print("❌ 请输入有效选择！")
            continue

        if choice == '1':
            demo_knowledge_retrieval(rag_system)

        elif choice == '2':
            print("\n💬 自定义查询")
            print("-" * 40)
            user_query = input("请输入您的测试相关问题: ").strip()
            if user_query:
                print(f"\n🔍 正在检索相关知识...")
                relevant_docs = rag_system.retrieve_relevant_knowledge(user_query, top_k=3)

                print("\n📚 检索结果:")
                for i, doc in enumerate(relevant_docs, 1):
                    print(f"\n  {i}. 【{doc['title']}】")
                    print(f"     📄 {doc['content'][:80]}...")
                    print(f"     🏷️  关键词: {', '.join(doc['keywords'])}")
                    print(f"     📂 类别: {doc['category']}")

                # 生成增强提示
                enhanced_prompt = rag_system.generate_enhanced_response(user_query, relevant_docs)
                print(f"\n💡 增强提示词已生成 (长度: {len(enhanced_prompt)} 字符)")

                show_prompt = input("\n是否查看完整的增强提示词? (y/n): ").strip().lower()
                if show_prompt == 'y':
                    print("\n📝 完整增强提示词:")
                    print("=" * 60)
                    print(enhanced_prompt)
                    print("=" * 60)
            else:
                print("❌ 请输入有效的问题！")

        elif choice == '3':
            print("\n📖 测试知识图谱浏览")
            print("-" * 40)

            print("🏷️  实体列表:")
            for entity_id, entity_data in kg.entities.items():
                print(f"  • {entity_data['properties']['name']} ({entity_id})")
                print(f"    类型: {entity_data['type']}")

            print("\n🔗 关系列表:")
            for relation_id, relation_data in kg.relations.items():
                print(f"  • {relation_id}: {relation_data['description']}")

            print("\n🔺 知识关系网络:")
            for head, relation, tail in kg.triples:
                head_name = kg.entities[head]['properties']['name']
                tail_name = kg.entities[tail]['properties']['name']
                print(f"  • {head_name} --[{relation}]--> {tail_name}")

            print(f"\n📊 图谱统计:")
            print(f"  实体总数: {len(kg.entities)}")
            print(f"  关系总数: {len(kg.relations)}")
            print(f"  三元组总数: {len(kg.triples)}")

        elif choice == '4':
            demo_embedding_similarity()

        elif choice == '5':
            print("\n感谢使用RAG演示系统！")
            break
        else:
            print("\n❌ 无效选择，请重新输入！")

def main():
    """
    主函数入口
    """
    try:
        demo_interactive_rag()
    except KeyboardInterrupt:
        print("\n程序被用户中断")
    except Exception as e:
        print(f"\n程序运行出错: {e}")
        print("这可能是由于依赖包版本冲突导致的")
        print("建议检查相关依赖包的安装")

if __name__ == "__main__":
    main()
