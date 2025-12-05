import json
import os
import time
import requests
import re
from typing import List, Dict, Any

# --- 【配置区】 ---

# 1. 文件夹和输出文件设置
INPUT_DIR = "边坡安全txt"  # 包含几十个TXT文件的文件夹名
OUTPUT_FILE = "side_slope_pretraining_corpus.jsonl" # 最终合并输出的JSONL文件
MAX_CHUNK_SIZE = 15000  # 限制每次API调用处理的字符数
API_CALL_DELAY = 5      # 每次API调用之间的延迟（秒），防止触发速率限制
# 定义模型用于分割语料的特殊分隔符
CORPUS_DELIMITER = "[--NEW-SLOPE-TEXT--]"

# 2. DeepSeek API 配置
# TODO: 请将您的API Key替换到此处或通过环境变量获取
DEEPSEEK_API_KEY = "sk-24ca4a5c12954f7e8be008b38b219306"
DEEPSEEK_BASE_URL = "https://api.deepseek.com/v1"
DEEPSEEK_MODEL = "deepseek-chat" 

# -------------------

class DeepSeekProcessor:
    def __init__(self, api_key: str):
        if not api_key or api_key == "YOUR_DEEPSEEK_API_KEY":
            raise ValueError("请在脚本中设置有效的 DEEPSEEK_API_KEY。")
        self.api_key = api_key
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }

    def _call_deepseek_api(self, messages: List[Dict[str, str]]) -> Dict:
        """调用 DeepSeek 聊天API，增加 JSON 解析的鲁棒性"""
        url = f"{DEEPSEEK_BASE_URL}/chat/completions"
        payload = {
            "model": DEEPSEEK_MODEL,
            "messages": messages,
            "stream": False,
            "temperature": 0.1,  
        }
        
        try:
            response = requests.post(url, headers=self.headers, json=payload, timeout=120)
            response.raise_for_status() 
            
            # 安全地尝试解析 JSON
            try:
                return response.json()
            except json.JSONDecodeError as e:
                # 捕获 JSON 解析错误，这是您之前遇到的问题
                print(f"API调用成功 (Status: {response.status_code})，但JSON解析失败: {e}")
                print(f"原始响应文本开头: {response.text[:200]}...")
                return {}
            
        except requests.exceptions.RequestException as e:
            if e.response is not None:
                # 打印详细的 API 错误响应
                print(f"API调用失败: {e}. 响应内容: {e.response.text}")
            else:
                print(f"API调用失败: {e}")
            return {}

    def process_chunk_to_corpus(self, text_chunk: str, doc_name: str) -> List[Dict[str, str]]:
        """
        利用 DeepSeek API 将文本块转换为纯文本语料（使用分隔符）。
        """
        # 简化 System Prompt，只关注清洗和分割
        system_prompt = (
            "你是一名专业的语料处理专家，正在为大型语言模型进行边坡领域增量预训练准备语料。你的任务是：\n"
            "1. **清洗**输入的OCR文本中的所有噪声、乱码、多余的换行符和不规范的符号。\n"
            "2. 将清洗后的文本**重组**为流畅、连贯、逻辑清晰的中文段落，专注于边坡、地质、矿山安全领域的知识。\n"
            "3. 将重组后的文本**分割**成长度适中的独立语料条目（每条语料长度应在150到500个字符之间）。\n"
            f"4. **每条语料之间必须使用特殊的标记符 `{CORPUS_DELIMITER}` 进行分隔。**\n"
            "5. 输出结果必须是直接的语料文本，不包含任何解释性文字、Markdown格式包裹（如```）或开头或结尾的额外文字。"
        )
        
        user_content = f"待处理文档片段（来自文件: {doc_name}）：\n\n{text_chunk}"

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content}
        ]
        
        api_result = self._call_deepseek_api(messages)
        
        if not api_result or 'choices' not in api_result:
            return []

        try:
            raw_response_text = api_result['choices'][0]['message']['content']
            
            # 去除可能存在的 Markdown 或代码块包裹
            raw_response_text = re.sub(r'^\s*```[a-z]*\s*|\s*```\s*$', '', raw_response_text, flags=re.MULTILINE | re.IGNORECASE).strip()

            # **本地解析：** 使用分隔符进行分割
            raw_texts = [text.strip() for text in raw_response_text.split(CORPUS_DELIMITER) if text.strip()]
            
            # 转换为 JSONL 格式 (每条 {"text": "..."})
            corpus_list = [{"text": text} for text in raw_texts]
            
            if not corpus_list:
                 print(f"警告: {doc_name} API返回内容为空或无法分割，跳过。")
                 return []
                 
            print(f"成功处理 {doc_name} 的 {len(corpus_list)} 条语料。")
            return corpus_list

        except KeyError:
            print(f"错误: {doc_name} 的API响应格式错误（缺少 choices 字段），跳过。")
            return []


def run_corpus_creation():
    """主函数：遍历文件夹并处理所有文件"""
    
    try:
        processor = DeepSeekProcessor(DEEPSEEK_API_KEY)
    except ValueError as e:
        print(f"配置错误: {e}")
        return

    if not os.path.exists(INPUT_DIR):
        print(f"错误: 输入文件夹 '{INPUT_DIR}' 不存在。请创建该文件夹并放入TXT文件。")
        return
        
    txt_files = [f for f in os.listdir(INPUT_DIR) if f.endswith('.txt')]
    if not txt_files:
        print(f"警告: 文件夹 '{INPUT_DIR}' 中没有找到任何 .txt 文件。")
        return

    print(f"发现 {len(txt_files)} 个TXT文件，开始处理并追加到 '{OUTPUT_FILE}'...")
    
    processed_count = 0
    
    for filename in txt_files:
        input_path = os.path.join(INPUT_DIR, filename)
        print(f"\n--- 正在处理文件: {filename} ---")
        
        try:
            with open(input_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except Exception as e:
            print(f"读取文件 {filename} 失败: {e}")
            continue
        
        # *** 输入预清洗：防止 OCR 乱码导致 500 错误 ***
        # 1. 编码解码，忽略无法处理的字符
        content = content.encode('utf-8', 'ignore').decode('utf-8')
        # 2. 移除所有 ASCII 范围内的控制字符（如 \x00 - \x1f, \x7f）
        content = re.sub(r'[\x00-\x1F\x7F]', '', content)
        # 3. 将所有空白字符（包括换行、制表符、多个空格）替换为一个空格
        content = ' '.join(content.split())
        
        if not content:
            print(f"  > 警告: 文件 {filename} 预清洗后为空，跳过。")
            continue
        
        # 简单分块处理
        content_chunks = [
            content[i:i + MAX_CHUNK_SIZE]
            for i in range(0, len(content), MAX_CHUNK_SIZE)
        ]

        file_corpus = []
        for i, chunk in enumerate(content_chunks):
            print(f"  > 正在处理第 {i+1}/{len(content_chunks)} 个文本块...")
            
            # 调用 DeepSeek API
            corpus_items = processor.process_chunk_to_corpus(chunk, filename)
            file_corpus.extend(corpus_items)
            
            # API调用后延迟，防止超速
            time.sleep(API_CALL_DELAY)

        if file_corpus:
            # 将处理后的语料追加到最终的JSONL文件
            with open(OUTPUT_FILE, 'a', encoding='utf-8') as f:
                for item in file_corpus:
                    # 确保每行都是一个有效的 JSON 对象
                    f.write(json.dumps(item, ensure_ascii=False) + '\n')
            processed_count += 1
            print(f"--- 文件 {filename} 处理完成。已追加 {len(file_corpus)} 条语料 ---")
            
    print(f"\n======== 全部处理完成 ========")
    print(f"成功处理 {processed_count} 个文件，所有语料已合并到 '{OUTPUT_FILE}'。")
    if processed_count < len(txt_files):
        print(f"注意: 有 {len(txt_files) - processed_count} 个文件处理失败或被跳过。")


if __name__ == "__main__":
    run_corpus_creation()