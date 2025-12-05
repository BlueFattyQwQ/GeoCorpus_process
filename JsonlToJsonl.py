import json

input_file = "sft_dataset.jsonl"  # 原 jsonl 文件
output_file = "sft_dataset.json"  # 输出 json 文件

data = []
with open(input_file, "r", encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if line:
            data.append(json.loads(line))

with open(output_file, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
