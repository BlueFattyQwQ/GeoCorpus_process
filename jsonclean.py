import json

input_file = "sft_dataset.json"     # 原始 JSON 文件
output_file = "sft_dataset_clean.json"  # 清理后的 JSON 文件

required_fields = ["instruction", "input", "output"]

# 读取原始 JSON
with open(input_file, "r", encoding="utf-8") as f:
    data = json.load(f)

cleaned_data = []

for idx, item in enumerate(data):
    clean_item = {}
    for field in required_fields:
        value = item.get(field, "")
        if not isinstance(value, str):
            value = ""  # 将 None 或非字符串替换为空字符串
        clean_item[field] = value
    cleaned_data.append(clean_item)

# 保存清理后的 JSON
with open(output_file, "w", encoding="utf-8") as f:
    json.dump(cleaned_data, f, ensure_ascii=False, indent=2)

print(f"清理完成，{len(cleaned_data)} 条数据已保存到 {output_file}")
