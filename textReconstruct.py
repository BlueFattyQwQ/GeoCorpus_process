import requests
import json
import time

def chunk_text_with_overlap(text, chunk_size=3000, overlap=500):
    """将文本分块，块间有重叠部分"""
    chunks = []
    start = 0
    text_length = len(text)
    
    while start < text_length:
        end = start + chunk_size
        if end >= text_length:
            chunks.append(text[start:])
            break
        
        # 尽量在段落边界处分割
        paragraph_break = text.rfind('\n', start, end)
        if paragraph_break != -1 and paragraph_break > start + chunk_size//2:
            end = paragraph_break
        
        chunks.append(text[start:end])
        start = end - overlap  # 设置重叠部分
    
    return chunks

def process_chunk_with_deepseek(chunk, api_key, max_retries=3):
    """增强版的API调用函数，包含重试机制"""
    url = "https://api.deepseek.com/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    prompt = f"""请将以下OCR文本重新整理成结构化的格式，保持原有技术内容的准确性：

{chunk}

要求：
1. 纠正OCR识别错误
2. 恢复逻辑段落结构
3. 保持专业术语准确性
4. 以markdown的格式用清晰的标题和段落组织内容，但是章节的的名字不要有数字编号
5.不要有任何多余的说明文字，只输出整理后的文本内容
6.图片相关的内容可以省略
"""

    data = {
        "model": "deepseek-chat",
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.1,
        "max_tokens": 4000  # 限制输出长度
    }
    
    for attempt in range(max_retries):
        try:
            print(f"第 {attempt + 1} 次尝试...")
            response = requests.post(
                url, 
                headers=headers, 
                json=data, 
                timeout=120  # 增加到120秒超时
            )
            
            if response.status_code == 200:
                result = response.json()
                return result['choices'][0]['message']['content']
            else:
                print(f"API调用失败，状态码: {response.status_code}")
                if response.status_code == 429:  # 频率限制
                    wait_time = 60  # 等待60秒
                    print(f"达到频率限制，等待 {wait_time} 秒")
                    time.sleep(wait_time)
                
        except requests.exceptions.Timeout:
            print(f"请求超时，第 {attempt + 1} 次重试")
            time.sleep(10)  # 等待10秒后重试
            
        except requests.exceptions.ConnectionError:
            print(f"连接错误，第 {attempt + 1} 次重试")
            time.sleep(30)  # 网络问题，等待更长时间
            
        except Exception as e:
            print(f"其他错误: {e}，第 {attempt + 1} 次重试")
            time.sleep(10)
    
    print(f"经过 {max_retries} 次尝试后仍然失败")
    return None
    
def merge_processed_chunks(processed_chunks):
    """合并处理后的文本块"""
    merged_text = ""
    
    for i, chunk in enumerate(processed_chunks):
        if chunk:
            if i > 0:
                # 简单的去重处理（可根据需要优化）
                overlap_start = find_best_merge_point(merged_text, chunk)
                if overlap_start != -1:
                    merged_text = merged_text[:overlap_start] + chunk
                else:
                    merged_text += "\n\n" + chunk
            else:
                merged_text = chunk
    
    return merged_text

def find_best_merge_point(text, new_chunk):
    """找到最佳合并点以避免重复"""
    # 简单的实现：检查末尾是否与新块开头重复
    for overlap_size in range(100, 10, -10):
        if text.endswith(new_chunk[:overlap_size]):
            return len(text) - overlap_size
    return -1

def process_ocr_text(input_file, output_file, api_key):
    """主处理函数"""
    # 读取原始文本
    with open(input_file, 'r', encoding='utf-8') as f:
        original_text = f.read()
    
    # 分块
    chunks = chunk_text_with_overlap(original_text)
    print(f"文本已分成 {len(chunks)} 个块")
    
    processed_chunks = []
    
    # 处理每个块
    for i, chunk in enumerate(chunks):
        print(f"处理第 {i+1}/{len(chunks)} 个块...")
        processed = process_chunk_with_deepseek(chunk, api_key)
        
        if processed:
            processed_chunks.append(processed)
            # 保存进度
            with open(f"temp_chunk_{i}.txt", 'w', encoding='utf-8') as f:
                f.write(processed)
        
        time.sleep(1)  # 避免API限制
    
    # 合并结果
    final_text = merge_processed_chunks(processed_chunks)
    
    # 保存最终结果
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(final_text)
    
    print(f"处理完成！结果已保存到 {output_file}")
    return final_text

# 使用示例
if __name__ == "__main__":
    api_key = "sk-24ca4a5c12954f7e8be008b38b219306"
    input_file = "朱兰铁矿铁路排土场稳定性分析报告.txt"
    output_file = "朱兰铁矿铁路排土场稳定性分析报告_STRUCTURED.txt"

    result = process_ocr_text(input_file, output_file, api_key)

  