import re
import json
from typing import List, Dict

class ImprovedDocumentProcessor:
    def __init__(self, api_key: str):
        self.api_key = api_key
    
    def load_document(self, file_path: str) -> str:
        """加载文档内容"""
        with open(file_path, 'r', encoding='utf-8') as file:
            return file.read()
    
    def split_by_chapters(self, content: str) -> List[Dict[str, str]]:
        """改进的章节分割逻辑"""
        chapters = []
        
        # 改进的正则表达式，匹配数字开头的章节标题
        # 匹配: "1 前言", "1.1 项目基本情况", "1.1.1 排土场设计概况" 等
        chapter_pattern = r'^(\d+(?:\.\d+)*)\s+([^\n]+)$'
        
        lines = content.split('\n')
        current_chapter = None
        
        for line_num, line in enumerate(lines):
            line = line.strip()
            if not line:
                continue
                
            match = re.match(chapter_pattern, line)
            if match:
                # 保存当前章节（如果有）
                if current_chapter and current_chapter["content"].strip():
                    chapters.append(current_chapter)
                
                # 开始新章节
                chapter_num = match.group(1)
                chapter_title = match.group(2)
                current_chapter = {
                    "number": chapter_num,
                    "title": chapter_title,
                    "full_title": f"{chapter_num} {chapter_title}",
                    "content": line + "\n"
                }
            else:
                # 添加到当前章节内容
                if current_chapter is not None:
                    current_chapter["content"] += line + "\n"
                else:
                    # 处理文档开头的非章节内容
                    current_chapter = {
                        "number": "0",
                        "title": "文档开头",
                        "full_title": "文档开头",
                        "content": line + "\n"
                    }
        
        # 添加最后一个章节
        if current_chapter and current_chapter["content"].strip():
            chapters.append(current_chapter)
        
        return chapters
    
    def create_prompt(self, chapter: Dict[str, str]) -> str:
        """创建处理提示词"""
        prompt = f"""请将以下技术文档章节内容转换为JSONL格式。要求：

1. 每个JSONL条目包含完整的知识点
2. 保持技术准确性和完整性
3. 数字和单位使用LaTeX格式表示，例如：$5\\sim 34\\text{{°}}$，$158.3\\text{{mm}}$，$1000\\text{{m}}$
4. 每个条目以"新疆金宝矿业有限责任公司露天排土场稳定性分析评价"开头
5. 保持原有的技术术语和结构

章节标题：{chapter['full_title']}
章节内容：
{chapter['content']}

请输出纯JSONL格式，不要额外解释："""
        return prompt
    
    def process_chapters(self, chapters: List[Dict[str, str]]) -> List[Dict[str, str]]:
        """处理所有章节（模拟API调用）"""
        all_entries = []
        
        for i, chapter in enumerate(chapters):
            print(f"处理章节 {i+1}/{len(chapters)}: {chapter['full_title']}")
            print(f"内容长度: {len(chapter['content'])} 字符")
            
            # 这里模拟API调用，实际使用时替换为真实的API调用
            prompt = self.create_prompt(chapter)
            print(f"提示词长度: {len(prompt)} 字符")
            print("-" * 50)
            
            # 模拟生成一些条目
            entries = self.mock_api_call(chapter)
            all_entries.extend(entries)
        
        return all_entries
    
    def mock_api_call(self, chapter: Dict[str, str]) -> List[Dict[str, str]]:
        """模拟API调用，生成示例条目"""
        # 这里只是模拟，实际使用时应该调用真实的API
        entries = []
        
        # 根据章节内容长度决定生成多少条目
        content_length = len(chapter['content'])
        if content_length > 2000:
            num_entries = 3
        elif content_length > 1000:
            num_entries = 2
        else:
            num_entries = 1
        
        for i in range(num_entries):
            entry = {
                "text": f"新疆金宝矿业有限责任公司露天排土场稳定性分析评价\n\n\n{chapter['full_title']}\n\n\n这是{chapter['full_title']}章节的第{i+1}个条目示例..."
            }
            entries.append(entry)
        
        return entries
    
    def save_jsonl(self, entries: List[Dict[str, str]], output_path: str):
        """保存JSONL文件"""
        with open(output_path, 'w', encoding='utf-8') as f:
            for entry in entries:
                f.write(json.dumps(entry, ensure_ascii=False) + '\n')

def test_chapter_splitting():
    """测试章节分割效果"""
    # 使用您提供的文档片段进行测试
    test_content = """1  前 言
1.1  项目基本情况
项目名称：新疆金宝矿业有限责任公司露天排土场稳定性分析评价
评价对象：新疆金宝矿业有限责任公司1号排土场、2号排土场
评价时间：2022年7月
1.1.1  排土场设计概况
新疆金宝矿业有限责任公司金宝铁矿采用露天采方式开采，设计规模400万t/a。
中冶北方工程技术有限公司于2015年完成了《新疆金宝矿业有限责任公司排土场总体规划研究》工作，规划了1号和2号两个排土场。
1.1.2  排土场现状情况
1）1号排土场
1号排土场北侧边坡已经按照《新疆富蕴县蒙库铁矿中段10-22号矿段1号及2号排土场生态修复工程施工设计方案》进行废石场土地平整，控制堆放坡度。
2）2号排土场
2号排土场目前主要在西侧排土作业，现状情况为西侧形成的排土平台包括1100m，1132m，1160m，1172m，1190m平台。
1.2  主要依据
1.2.1  主要依据的规范
本排土场现状稳定性评价项目实施过程中执行的主要法律、法规、规程、规范及标准有：
[1]《中华人民共和国安全生产法》（2014年12月1日起施行）；
1.2.2  项目依据的其它资料
1）新疆金宝矿业有限责任公司露天排土场稳定性分析评价合同；
2  排土场区工程地质特征 
2014年由中冶北方（大连）工程技术有限公司针对排土场规划设计开展了排土场堆排区域的勘察工作。
2.1  排土场区地形、地貌及气候特征
2.1.1  场地位置及交通条件
金宝铁矿行政区隶属于新疆维吾尔自治区阿勒泰地区富蕴县管辖，地理坐标：东经89°03′45″~89°56′15″；北纬47°30′00″~47°32′30″。"""
    
    processor = ImprovedDocumentProcessor("test_key")
    chapters = processor.split_by_chapters(test_content)
    
    print("章节分割测试结果:")
    print("=" * 60)
    for i, chapter in enumerate(chapters):
        print(f"章节 {i+1}:")
        print(f"  编号: {chapter['number']}")
        print(f"  标题: {chapter['title']}")
        print(f"  完整标题: {chapter['full_title']}")
        print(f"  内容长度: {len(chapter['content'])} 字符")
        print(f"  内容预览: {chapter['content'][:100]}...")
        print("-" * 40)

# 运行测试
test_chapter_splitting()