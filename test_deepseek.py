"""测试 DeepSeek API 连接"""

import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

from svt_assistant.config import config
from openai import OpenAI

def test_deepseek_connection():
    """测试 DeepSeek API 连接"""
    print("=" * 60)
    print("DeepSeek API 连接测试")
    print("=" * 60)
    
    # 检查配置
    if not config.USE_DEEPSEEK:
        print("❌ 错误: USE_DEEPSEEK 未设置为 true")
        return False
    
    if not config.DEEPSEEK_API_KEY:
        print("❌ 错误: DEEPSEEK_API_KEY 未配置")
        return False
    
    print(f"\n✓ USE_DEEPSEEK: {config.USE_DEEPSEEK}")
    print(f"✓ API Key 已配置 (长度: {len(config.DEEPSEEK_API_KEY)} 字符)")
    print(f"✓ 模型: {config.DEEPSEEK_MODEL}")
    print(f"✓ Base URL: {config.DEEPSEEK_BASE_URL}")
    
    # 初始化客户端
    try:
        client = OpenAI(
            api_key=config.DEEPSEEK_API_KEY,
            base_url=config.DEEPSEEK_BASE_URL
        )
        print("\n正在测试 API 连接...")
        
        # 测试简单请求（最小token消耗）
        response = client.chat.completions.create(
            model=config.DEEPSEEK_MODEL,
            messages=[
                {"role": "user", "content": "1"}
            ],
            max_tokens=1
        )
        
        content = response.choices[0].message.content
        usage = response.usage
        print(f"✓ API 连接成功！")
        print(f"✓ 响应: {content}")
        print(f"✓ Token 使用情况:")
        print(f"  - 输入 (prompt_tokens): {usage.prompt_tokens}")
        print(f"  - 输出 (completion_tokens): {usage.completion_tokens}")
        print(f"  - 总计 (total_tokens): {usage.total_tokens}\n")
        
        return True
        
    except Exception as e:
        print(f"\n❌ API 连接失败: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_deepseek_connection()
    sys.exit(0 if success else 1)

