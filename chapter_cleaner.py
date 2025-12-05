import json
import re
import os
from typing import List, Dict, Any

# --- 【配置区】 ---

# 1. 输入/输出文件设置
# 请将 'side_slope_pretraining_corpus.jsonl' 替换为您实际的 PT 语料文件名
INPUT_JSONL_FILE = "geo.jsonl" 
OUTPUT_JSONL_FILE = "geo_cleaned.jsonl"

# 2. 章节号正则表达式
# 匹配各种常见的章节、条目编号格式，并确保它们出现在段落的开头
CHAPTER_PATTERN = re.compile(
    r'^('  # 匹配行首
    # 匹配数字点格式：1. 或 1.1 或 1.1.1 (最多6层)
    r'\s*\d{1,3}(\.\d{1,3}){0,5}[.．]\s*|' 
    # 匹配中文数字格式：一、或 (一)
    r'\s*[一二三四五六七八九十]{1,3}[、]\s*|' 
    r'\s*\([\u4e00-\u9fa5]{1,3}\)\s*|' # (一)
    # 匹配带括号的数字/字母：(1)、[1]、a)、(a)
    r'\s*[\(\[][A-Za-z0-9]{1,3}[\)\]]\s*|' 
    # 匹配Markdown标题：# ## ###
    r'\s*#+\s*'
    r')', 
    re.IGNORECASE | re.UNICODE | re.MULTILINE 
)

# -------------------

def clean_chapter_numbers(text: str) -> str:
    """
    对单个文本段落执行章节号去除操作。
    """
    # 由于语料已经被LLM清洗并合并成段落，所以我们需要逐行处理，然后重新合并。
    # 1. 按换行符分割，方便匹配行首的章节号
    lines = text.splitlines()
    cleaned_lines = []

    for line in lines:
        # 使用正则表达式在行首匹配章节号，并替换为空字符串
        cleaned_line = CHAPTER_PATTERN.sub('', line, count=1).strip()
        
        # 保留清洗后非空的行
        if cleaned_line:
            cleaned_lines.append(cleaned_line)
            
    # 2. 重新组合成单个段落，用空格连接
    cleaned_text = ' '.join(cleaned_lines)
    
    # 3. 再次去除多余的空格，保证语料整洁
    cleaned_text = ' '.join(cleaned_text.split())