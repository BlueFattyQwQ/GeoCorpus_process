import json
import random
import os
from typing import List, Dict

# --- 【设置区】 ---
# 1. 文件路径设置
GENERAL_DATA_PATH = "general.jsonl"  # 你的通用数据集文件路径 (500MB)
SLOPE_DATA_PATH = "geo.jsonl"          # 你的边坡领域数据集文件路径 (1.3MB)
OUTPUT_DATA_PATH = "geo_corpus.jsonl" # 最终混合输出的文件名

# 2. 过采样设置 (核心参数)
# 估算重复次数：500MB / 1.3MB ≈ 385 次。我们取 400 次，确保领域数据获得高权重。
# 如果通用数据行数多，但总字节数小，这个数字可能需要调整，但 400 是一个很好的起点。
REPETITION_FACTOR = 50
# --------------------

def load_jsonl(file_path: str) -> List[Dict]:
    """从 JSONL 文件加载所有样本"""
    print(f"正在加载文件: {file_path}...")
    samples = []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                samples.append(json.loads(line.strip()))
        print(f"文件加载完成。总共加载了 {len(samples)} 条样本。")
        return samples
    except FileNotFoundError:
        print(f"错误: 文件未找到，请检查路径是否正确: {file_path}")
        return []
    except json.JSONDecodeError as e:
        print(f"错误: JSON 解析失败，请检查文件格式是否正确: {file_path} (行号可能在 {e.lineno})")
        return []

def mix_and_save_data(general_samples: List[Dict], slope_samples: List[Dict]):
    """混合、过采样和保存数据"""

    # 1. 检查数据是否为空
    if not general_samples or not slope_samples:
        print("警告: 至少有一个数据集为空，操作终止。")
        return

    # 2. 过采样领域数据 (Over-sampling)
    print(f"正在对边坡数据进行过采样，重复 {REPETITION_FACTOR} 次...")
    over_sampled_slope_samples = slope_samples * REPETITION_FACTOR
    
    # 3. 混合数据集
    mixed_samples = general_samples + over_sampled_slope_samples
    print(f"数据集混合完成。")
    print(f"通用样本数: {len(general_samples)} 条")
    print(f"边坡（重复后）样本数: {len(over_sampled_slope_samples)} 条")
    print(f"总训练样本数: {len(mixed_samples)} 条")

    # 4. 随机打乱样本顺序 (Shuffling)
    # **非常关键**：必须打乱，以确保通用和领域知识在训练过程中交替出现。
    print("正在随机打乱所有样本顺序...")
    random.shuffle(mixed_samples)

    # 5. 保存到输出文件
    print(f"正在保存混合后的数据到 {OUTPUT_DATA_PATH}...")
    with open(OUTPUT_DATA_PATH, 'w', encoding='utf-8') as f:
        for item in mixed_samples:
            # 确保输出的 JSONL 格式正确，每行一个 JSON 对象
            f.write(json.dumps(item, ensure_ascii=False) + '\n')

    print("--- 混合完成 ---")
    print(f"最终混合文件已生成: {os.path.abspath(OUTPUT_DATA_PATH)}")


if __name__ == "__main__":
    # 确保随机性
    random.seed(42) 

    # 加载两个数据集
    general_data = load_jsonl(GENERAL_DATA_PATH)
    slope_data = load_jsonl(SLOPE_DATA_PATH)

    # 执行混合和保存
    mix_and_save_data(general_data, slope_data)