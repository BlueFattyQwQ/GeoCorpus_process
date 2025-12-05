from datasets import load_dataset
import json

# 1. 定义数据集名称和抽取数量
# 注意：WuDao 10B 很大，这里仅加载默认的 'default' 配置
DATASET_NAME = "mdokl/WuDaoCorpora2.0-RefinedEdition60GTXT"
NUM_SAMPLES_TO_TAKE = 100000  # 假设我们只需要前 10万 条数据作为通用子集
OUTPUT_FILE = r"D:\code\transfer_corpusgeneral_subset_100k.jsonl"

try:
    # 2. 加载数据集
    # 只需要加载 'train' 拆分
    print(f"正在加载数据集: {DATASET_NAME}...")
    dataset = load_dataset(DATASET_NAME, split='train', trust_remote_code=True)
    print("数据集加载完成。")

    # 3. 抽取前 N 个样本
    print(f"正在抽取前 {NUM_SAMPLES_TO_TAKE} 个样本...")
    subset = dataset.select(range(NUM_SAMPLES_TO_TAKE))

    # 4. 将子集保存为新的 JSONL 文件
    # LLaMA-Factory 通常要求数据格式为 {"text": "..."} 或 {"prompt": "...", "response": "..."}
    # WuDao 数据集通常已经是文本格式，假设其列名为 'text'
    print(f"正在将子集保存到 {OUTPUT_FILE}...")
    
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        for i, item in enumerate(subset):
            # 确保每行都是一个有效的 JSON 对象
            json_object = {"text": item["text"]}
            f.write(json.dumps(json_object, ensure_ascii=False) + '\n')
            
            # 简单进度显示
            if (i + 1) % 10000 == 0:
                print(f"已处理 {i + 1} 条样本...")

    print(f"成功创建通用数据集子集文件: {OUTPUT_FILE}")

except Exception as e:
    print(f"处理数据集时发生错误: {e}")
    print("请检查您的网络连接、库版本以及数据集名称是否正确。")