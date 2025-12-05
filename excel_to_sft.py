import pandas as pd
import json

# ===== 配置 =====
EXCEL_PATH = "slope_with_advice.xlsx"           # 你的excel路径
OUTPUT_JSONL = "sft_dataset.jsonl"  # 输出jsonl文件 (追加写入)

# ===== 读取 Excel =====
df = pd.read_excel(EXCEL_PATH)

print(f"共读取到 {len(df)} 条数据，开始转换为 Alpaca JSONL ...")

with open(OUTPUT_JSONL, "a", encoding="utf-8") as f_out:
    for idx, row in df.iterrows():
        instruction = "根据以下边坡信息进行稳定性评级并给出治理建议："

        # 构建 input 提示文本
        input_text = (
            f"花岗岩粘聚力: {row['花岗岩粘聚力']} kPa\n"
            f"花岗岩内摩擦角: {row['花岗岩内摩擦角']} °\n"
            f"绿泥石英片岩粘聚力: {row['绿泥石英片岩粘聚力']} kPa\n"
            f"绿泥石英片岩内摩擦角: {row['绿泥石英片岩内摩擦角']} °\n"
            f"铁矿粘聚力: {row['铁矿粘聚力']} kPa\n"
            f"铁矿内摩擦角: {row['铁矿内摩擦角']} °\n"
            f"计算方法: {row['计算方法']}\n"
            f"荷载条件: {row['荷载条件']}\n"
            f"危岩体发育情况: {row['危岩体']}\n"
            f"裂缝情况: {row['裂缝']}\n"
            f"降雨等级: {row['降雨等级']}\n"
        )

        # Output 由稳定性评价 + 建议 组成
        output_text = (
            f"稳定性分级: {row['稳定性分级']}\n"
            f"治理建议: {row['治理建议']}"
        )

        # 构建 Alpaca JSON 结构
        alpaca_item = {
            "instruction": instruction,
            "input": input_text,
            "output": output_text
        }

        # 以 JSONL 追加写入
        f_out.write(json.dumps(alpaca_item, ensure_ascii=False) + "\n")

        print(f"已处理第 {idx + 1}/{len(df)} 条数据")

print("🎉 已全部写入 sft_dataset.jsonl (追加模式)")
