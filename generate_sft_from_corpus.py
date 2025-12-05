import json
import random
import requests
from tqdm import tqdm

# ======== 配置 ========
API_KEY = "sk-24ca4a5c12954f7e8be008b38b219306"
INPUT_FILE = "geo_corpus.jsonl"    # 输入的语料文件，每行是 {"text": "..."}
OUTPUT_FILE = "sft_dataset.jsonl"  # 输出的SFT文件
NUM_SAMPLES = 1000                 # 抽取样本数
MODEL = "deepseek-chat"
API_URL = "https://api.deepseek.com/v1/chat/completions"
# ======================

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

def call_deepseek(prompt: str) -> dict:
    """调用 DeepSeek API 生成 instruction/input/output"""
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": "你是一名智能的知识工程师，任务是将文本知识转化为SFT训练样本。"},
            {"role": "user", "content": f"""
以下是一段文本，请你根据内容生成一个有助于模型学习的指令数据样例。
要求输出JSON格式如下：
{{
  "instruction": "用户的问题或任务",
  "input": "（如果有补充背景则填，否则为空字符串）",
  "output": "针对该文本的正确回答"
}}
文本内容如下：
{prompt}
请直接输出JSON对象，不要添加额外解释、前后缀或markdown。
"""}
        ],
        "temperature": 0.3
    }

    try:
        response = requests.post(API_URL, headers=headers, json=payload, timeout=120)
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"]
    except Exception as e:
        print(f"⚠️ API调用失败：{e}")
        return None

# ======== 主逻辑 ========
def main():
    # 1. 加载语料
    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        lines = [json.loads(line) for line in f if line.strip()]

    print(f"共加载 {len(lines)} 条语料。")

    # 2. 随机抽样
    samples = random.sample(lines, min(NUM_SAMPLES, len(lines)))
    print(f"随机抽取 {len(samples)} 条样本。")

    # 3. 调用API生成SFT数据
    sft_data = []
    for item in tqdm(samples, desc="生成SFT样例"):
        text = item["text"]
        result = call_deepseek(text)
        if not result:
            continue

        # 尝试解析成JSON
        try:
            sft_item = json.loads(result)
            # 校验字段
            if all(k in sft_item for k in ["instruction", "input", "output"]):
                sft_data.append(sft_item)
        except json.JSONDecodeError:
            # 如果返回不是JSON，就跳过
            continue

    # 4. 保存为 JSONL
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        for item in sft_data:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")

    print(f"✅ 已生成 {len(sft_data)} 条 SFT 数据，保存在 {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
