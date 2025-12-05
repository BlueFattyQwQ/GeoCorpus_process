import os
import requests
import json
import re

# 替换为您的 DeepSeek API Key
DEEPSEEK_API_KEY = "sk-24ca4a5c12954f7e8be008b38b219306"
API_URL = "https://api.deepseek.com/chat/completions"
MODEL_NAME = "deepseek-chat" 

# 根据您的测试结果，设置 API 允许的最大输出 Token
MAX_OUTPUT_TOKENS = 2048 

# 设定每个输入块的字数/字符数。
# 1024个Token中，大约一半是JSON和LaTeX开销。
# 我们保守设置每个块的字符数，以确保转换后的输出不会轻易超过 1024 Token。
CHUNK_SIZE_CHARS = 1500 

# 设定每个输入块的最大字符数（安全上限，防止模型输出溢出 1024 Token）
MAX_CHUNK_CHARS = 3000  
# 保留前一个块的多少字符作为重叠（可选，提高连贯性）
OVERLAP_CHARS = 300     

def split_text_by_delimiter(text: str, max_chars: int, overlap_chars: int) -> list[str]:
    """
    按逻辑分隔符（空行）切分文本，同时确保每个块不超过最大字符数。
    并添加章节标题作为块的头部上下文。
    """
    lines = text.split('\n')
    chunks = []
    current_chunk_lines = []
    current_length = 0
    current_heading = "" # 用于存储最新的章节标题

    for line in lines:
        line_length = len(line) + 1 # +1 for the newline character

        # 1. 更新当前章节标题 (假设标题行通常以数字+点开头)
        if re.match(r'^\s*(\d+(\.\d+){0,4}\s)', line.strip()):
            current_heading = line.strip()

        # 2. 检查当前行是否会导致块溢出
        if current_length + line_length > max_chars and current_chunk_lines:
            # 块满了，保存当前块
            chunk_content = '\n'.join(current_chunk_lines)
            chunks.append(chunk_content)
            
            # 为下一个块准备：清除当前内容，并保留前文的重叠
            current_chunk_lines = []
            
            # 尝试在下一个块开头添加最新的章节标题，确保语义连贯
            if current_heading and current_heading not in current_chunk_lines:
                 current_chunk_lines.append(current_heading)

            # 将前一个块的末尾作为重叠内容添加到新块的开头
            # 找到一个合理的重叠点（例如：从倒数几行开始）
            overlap_lines = chunk_content.split('\n')[-3:] 
            for ol in overlap_lines:
                if ol.strip() and ol not in current_chunk_lines:
                    current_chunk_lines.append(ol)
            
            current_length = len('\n'.join(current_chunk_lines)) + line_length
        
        # 3. 添加当前行到块中
        current_chunk_lines.append(line)
        current_length += line_length

    # 处理最后一个块
    if current_chunk_lines:
        chunks.append('\n'.join(current_chunk_lines))
        
    return chunks

def call_deepseek_api(chunk_content: str, api_key: str) -> str | None:
    """
    调用 DeepSeek API 转换单个文本块。
    """
    system_prompt = """
你是一个技术文档处理助手，负责将技术文档转换为JSONL格式。请严格按照以下格式要求处理：

**输出格式要求：**
1. 每个JSONL条目必须是有效的JSON格式
2. 每个条目包含一个"text"字段
3. 文本以"新疆金宝矿业有限责任公司露天排土场稳定性分析评价"开头
4. 数字和单位使用LaTeX格式表示
5. 保持原有的技术术语和结构

**参考样例：**
'''
{"text": "新疆金宝矿业有限责任公司露天排土场稳定性分析评价\\n\\n\\n\\n\\n项目基本情况\\n\\n\\n项目名称：新疆金宝矿业有限责任公司露天排土场稳定性分析评价\\n评价对象：新疆金宝矿业有限责任公司 $1$ 号排土场、$2$ 号排土场\\n评价时间：$2022$ 年 $7$ 月\\n\\n$1.1.1$ 排土场设计概况\\n新疆金宝矿业有限责任公司金宝铁矿采用露天采方式开采，设计规模 $400$ 万 $\\\\text{t/a}$。\\n中冶北方工程技术有限公司于 $2015$ 年完成了《新疆金宝矿业有限责任公司排土场总体规划研究》工作，规划了 $1$ 号和 $2$ 号两个排土场。"}
'''

请严格按照上述样例的格式输出，不要额外解释。
"""
    
    user_prompt = f"""
    请将以下工程报告文本片段进行结构化和 LaTeX 格式转换。

    [文本片段开始]
    {chunk_content}
    [文本片段结束]
    """

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": MODEL_NAME,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "temperature": 0.1,  
        "stream": False,
        "max_tokens": MAX_OUTPUT_TOKENS, # 使用设定的最大输出长度
    }

    try:
        response = requests.post(API_URL, headers=headers, data=json.dumps(payload), timeout=60) # 缩短超时时间到 60s
        response.raise_for_status()
        
        response_data = response.json()
        
        if response_data and response_data.get('choices'):
            model_output = response_data['choices'][0]['message']['content']
            # 清理可能的 Markdown 块
            model_output = re.sub(r'```jsonl|```', '', model_output).strip()
            return model_output
        else:
            print(f"警告：API 响应中未找到有效内容，响应数据：{response_data}")
            return None

    except requests.exceptions.RequestException as e:
        print(f"API 请求失败: {e}")
        return None
    except json.JSONDecodeError:
        print(f"API 响应解析失败，收到的文本：{response.text}")
        return None

def main():
    if DEEPSEEK_API_KEY == "YOUR_DEEPSEEK_API_KEY":
        print("错误：请先将 DEEPSEEK_API_KEY 替换为您的实际 Key。")
        return

    # --- 1. 读取完整文档 ---
    try:
        input_filename = "新疆金宝矿业有限责任公司.txt"
        with open(input_filename, "r", encoding="utf-8") as f:
             full_report_text = f.read()
    except FileNotFoundError:
        print(f"错误：未找到输入文件 '{input_filename}'。请创建此文件并粘贴报告内容。")
        return

    # --- 2. 切片处理 ---
    chunks = split_text_by_delimiter(full_report_text, MAX_CHUNK_CHARS, OVERLAP_CHARS)
    total_chunks = len(chunks)
    print(f"文档已切分为 {total_chunks} 个片段，每个片段最大 {MAX_CHUNK_CHARS} 字符。")
    
    combined_jsonl = []
    
    for i, chunk in enumerate(chunks):
        print(f"\n--- 正在处理片段 {i+1}/{total_chunks} ---")
        
        # 调用 API 转换片段
        jsonl_output = call_deepseek_api(chunk, DEEPSEEK_API_KEY)
        
        if jsonl_output:
            # 将每个片段返回的 JSONL 文本行合并到列表中
            # 过滤掉空行，防止合并后出现空 JSON 对象
            for line in jsonl_output.split('\n'):
                if line.strip():
                    combined_jsonl.append(line)
        else:
            print(f"警告：片段 {i+1} 转换失败，跳过该片段。")
    
    # --- 3. 合并与保存结果 ---
    output_filename = "新疆金宝矿业有限责任公司.jsonl"
    final_output_text = '\n'.join(combined_jsonl)

    with open(output_filename, "w", encoding="utf-8") as f:
        f.write(final_output_text)
        
    print(f"\n--- 转换完成！ ---")
    print(f"总共处理了 {total_chunks} 个片段。")
    print(f"合并后的 JSONL 结果已保存到 {output_filename} 文件。")

if __name__ == "__main__":
    main()