import os
from modelscope.hub.snapshot_download import snapshot_download

# --- 配置参数 ---
# 确保 MODEL_ID 是您需要的纯文本 Base 模型
MODEL_ID = 'qwen/Qwen2-7B' 
# 设置本地保存模型的临时路径
TARGET_DIR = 'E:/temp/Qwen2-7B-new' # 替换为您 PC 上的实际临时路径
# -----------------

def download_model():
    """下载指定 ModelScope 模型到本地目录"""
    if not os.path.exists(TARGET_DIR):
        os.makedirs(TARGET_DIR)
        print(f"已创建目标目录: {TARGET_DIR}")

    print(f"🚀 开始下载模型: {MODEL_ID} 到 {TARGET_DIR}")
    
    try:
        # 移除 allow_symlink 参数，以兼容旧版本的 ModelScope
        local_path = snapshot_download(
            model_id=MODEL_ID, 
            cache_dir=TARGET_DIR 
            # 删除了 allow_symlink=True
        )
        
        print(f"\n✅ 模型下载完成！本地路径: {local_path}")
        print("请检查该文件夹，确认所有文件（如 config.json, safetensors 文件）都已存在。")
        
    except Exception as e:
        print(f"\n❌ 模型下载失败，请检查 Model ID 或网络连接: {e}")

if __name__ == '__main__':
    download_model()