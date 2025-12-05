import json
import re
import random
import os

# 配置部分
INPUT_FILE = 'geo_corpus.jsonl'
OUTPUT_FILE = 'geo_corpus_cleaned.jsonl'

# 过滤阈值：小于这个长度的文本将被丢弃
MIN_LENGTH = 50

# 垃圾关键词列表 (根据之前的分析添加)
DIRTY_KEYWORDS = [
    "请稍等，我为您转接",
    "10秒后自动跳转",
    "点击跳转",
    "404 Not Found",
    "版权所有",
    "广告",
    "页面不存在",
    "自动回复",
    "Browser verification",
]

# 正则表达式：匹配章节号 (如 1.1.1, 10.2.5)
# 解释：
# ^\s* : 行首可能有空白
# \d+  : 数字
# (\.\d+){2,} : 匹配 .数字 至少重复2次 (即匹配 x.x.x 格式，避免误伤 x.x)
CHAPTER_PATTERN = re.compile(r'(^\s*\d+(\.\d+){2,})|(\s\d+(\.\d+){2,}\s)')

def clean_corpus(input_path, output_path):
    print(f"正在处理文件: {input_path} ...")
    
    valid_data = []
    stats = {
        "total_read": 0,
        "removed_chapter": 0,
        "removed_keyword": 0,
        "removed_short": 0,
        "kept": 0
    }

    try:
        with open(input_path, 'r', encoding='utf-8') as f:
            for line in f:
                stats["total_read"] += 1
                if not line.strip():
                    continue
                
                try:
                    item = json.loads(line)
                    # 假设数据在 'text' 字段，如果你的字段名不同（如 'content'），请修改这里
                    content = item.get('text', '') or item.get('content', '')
                    
                    # 1. 长度过滤
                    if len(content) < MIN_LENGTH:
                        stats["removed_short"] += 1
                        continue

                    # 2. 关键词过滤
                    if any(kw in content for kw in DIRTY_KEYWORDS):
                        stats["removed_keyword"] += 1
                        continue

                    # 3. 章节号过滤
                    # 如果你想只要包含章节号就整条删除：
                    if CHAPTER_PATTERN.search(content):
                        stats["removed_chapter"] += 1
                        continue
                    
                    # 如果你只想删除章节号文本但保留内容，可以用 re.sub 替换，
                    # 但根据你的描述是"删除带章节号的数据"，所以这里采用整条删除策略。

                    valid_data.append(item)

                except json.JSONDecodeError:
                    print(f"警告: 第 {stats['total_read']} 行不是有效的 JSON")
                    continue

    except FileNotFoundError:
        print(f"错误: 找不到文件 {input_path}")
        return

    # 4. 全局打乱顺序
    print("正在打乱数据顺序...")
    random.shuffle(valid_data)

    # 写入新文件
    print(f"正在写入到 {output_path} ...")
    with open(output_path, 'w', encoding='utf-8') as f:
        for item in valid_data:
            f.write(json.dumps(item, ensure_ascii=False) + '\n')
            stats["kept"] += 1

    # 打印统计结果
    print("-" * 30)
    print("清洗完成！统计报告：")
    print(f"读取总行数: {stats['total_read']}")
    print(f"因含有章节号(x.x.x)删除: {stats['removed_chapter']}")
    print(f"因含有垃圾关键词删除: {stats['removed_keyword']}")
    print(f"因长度过短(<{MIN_LENGTH})删除: {stats['removed_short']}")
    print(f"最终保留数据: {stats['kept']}")
    print(f"保留率: {stats['kept'] / stats['total_read'] * 100:.2f}%" if stats['total_read'] > 0 else "保留率: 0%")
    print("-" * 30)

if __name__ == "__main__":
    clean_corpus(INPUT_FILE, OUTPUT_FILE)