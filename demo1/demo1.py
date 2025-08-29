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

import os
import sys
from src2.data_preprocessing import load_and_preprocess_data

def run_complete_pipeline():
    """
    运行完整的机器学习管道
    """
    print("=== 软件缺陷预测机器学习项目 ===\n")

    # 步骤1: 生成数据集
    print("步骤1: 生成示例数据集...")
    try:
        import src2.generate_dataset as generate_dataset
        dataset = generate_dataset.generate_software_defect_dataset(n_samples=1000, n_features=8)
        generate_dataset.save_dataset(dataset, 'your_dataset.csv')
        print("✓ 数据集生成完成\n")
    except Exception as e:
        print(f"✗ 数据集生成失败: {e}\n")
        return

    # 步骤2: 训练模型
    print("步骤2: 训练神经网络模型...")
    try:
        import src2.train as train
        model, history = train.train_model(epochs=30, batch_size=32)
        print("✓ 模型训练完成\n")
    except Exception as e:
        print(f"✗ 模型训练失败: {e}\n")
        return

    # 步骤3: 评估模型
    print("步骤3: 评估模型性能...")
    try:
        import src2.evaluate as evaluate
        test_acc, test_loss = evaluate.evaluate_model()
        print("✓ 模型评估完成\n")
    except Exception as e:
        print(f"✗ 模型评估失败: {e}\n")
        return

    # 步骤4: 预测示例
    print("步骤4: 进行预测示例...")
    try:
        import src2.predict as predict
        predictions, probabilities = predict.batch_predict_examples()
        print("✓ 预测示例完成\n")
    except Exception as e:
        print(f"✗ 预测示例失败: {e}\n")
        return

    print("=== 项目运行完成 ===")
    print("生成的文件:")
    files = [
        'your_dataset.csv',
        'defect_prediction_model.pth',
        'best_model.pth',
        'training_history.png',
        'confusion_matrix.png',
        'prediction_distribution.png'
    ]

    for file in files:
        if os.path.exists(file):
            print(f"✓ {file}")
        else:
            print(f"✗ {file}")

if __name__ == "__main__":
    run_complete_pipeline()
