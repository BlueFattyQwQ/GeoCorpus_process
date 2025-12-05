import pandas as pd
import requests
import time

API_KEY = "sk-24ca4a5c12954f7e8be008b38b219306"
INPUT_FILE = "SFTdata.xlsx"      # 你的Excel文件名
OUTPUT_FILE = "slope_with_advice.xlsx"

URL = "https://api.deepseek.com/chat/completions"
HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

# ======== 调用 DeepSeek 获取治理建议 ========
def ask_deepseek(prompt, retry=3):
    data = {
        "model": "deepseek-chat",
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.2,
        "max_tokens": 500
    }

    for i in range(retry):
        try:
            response = requests.post(URL, headers=HEADERS, json=data, timeout=60)
            if response.status_code == 200:
                result = response.json()
                return result["choices"][0]["message"]["content"].strip()
            else:
                print("请求失败：", response.status_code, response.text)

        except Exception as e:
            print(f"⚠️ 第 {i+1} 次调用失败：{e}")
            time.sleep(3)

    return ""


# ======== 主流程：读取Excel并生成治理建议 ========
df = pd.read_excel(INPUT_FILE)

# 如果没有“治理建议”列，则创建
if "治理建议" not in df.columns:
    df["治理建议"] = ""

for index, row in df.iterrows():
    print(f"正在处理第 {index + 1} 行数据...")

    # 组织 input 信息
    prompt = f"""
你是一名资深边坡治理专家，请根据以下边坡参数给出稳定性治理建议。

边坡信息如下：
花岗岩粘聚力：{row['花岗岩粘聚力']}
花岗岩内摩擦角：{row['花岗岩内摩擦角']}
绿泥石英片岩粘聚力：{row['绿泥石英片岩粘聚力']}
绿泥石英片岩内摩擦角：{row['绿泥石英片岩内摩擦角']}
铁矿粘聚力：{row['铁矿粘聚力']}
铁矿内摩擦角：{row['铁矿内摩擦角']}
计算方法：{row['计算方法']}
荷载条件：{row['荷载条件']}
危岩体情况：{row['危岩体']}
裂缝情况：{row['裂缝']}
降雨等级：{row['降雨等级']}
稳定性分级：{row['稳定性分级']}

请输出：边坡稳定性治理建议（专业、简洁、可执行），分点作答。
注意只需要输出治理建议内容，不要包含其他说明文字。
"""

    advice = ask_deepseek(prompt)
    df.at[index, "治理建议"] = advice
    time.sleep(1)  # 防止 API 频率限制

df.to_excel(OUTPUT_FILE, index=False)
print("🎉 处理完成！已写入新文件：", OUTPUT_FILE)
