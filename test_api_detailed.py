"""详细测试 OpenAI API，包括账户信息"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from svt_assistant.config import config
from openai import OpenAI

def test_api_detailed():
    """详细测试 API"""
    print("=" * 70)
    print("OpenAI API 详细测试")
    print("=" * 70)
    
    # 检查 API Key
    if not config.OPENAI_API_KEY:
        print("❌ API Key 未配置")
        return
    
    print(f"\n✓ API Key 已配置")
    print(f"  - 长度: {len(config.OPENAI_API_KEY)} 字符")
    print(f"  - 前缀: {config.OPENAI_API_KEY[:15]}...")
    print(f"  - 模型: {config.OPENAI_MODEL}")
    
    # 初始化客户端
    client = OpenAI(api_key=config.OPENAI_API_KEY)
    
    # 测试 1: 列出模型（不需要配额）
    print("\n" + "-" * 70)
    print("测试 1: 列出模型（不需要配额）")
    print("-" * 70)
    try:
        models = client.models.list()
        print(f"✓ 成功获取模型列表: {len(models.data)} 个模型")
        print("  API 连接正常！")
    except Exception as e:
        print(f"❌ 获取模型列表失败: {e}")
        return
    
    # 测试 2: 尝试获取账户信息
    print("\n" + "-" * 70)
    print("测试 2: 检查账户信息")
    print("-" * 70)
    try:
        # 尝试获取使用情况（如果 API 支持）
        usage = client.usage.retrieve()
        print(f"✓ 账户信息: {usage}")
    except Exception as e:
        if "not found" in str(e).lower() or "does not exist" in str(e).lower():
            print("⚠️  无法获取账户信息（可能需要其他 API）")
        else:
            print(f"⚠️  获取账户信息失败: {e}")
    
    # 测试 3: 尝试简单的聊天请求
    print("\n" + "-" * 70)
    print("测试 3: 尝试聊天请求（需要配额）")
    print("-" * 70)
    try:
        response = client.chat.completions.create(
            model=config.OPENAI_MODEL,
            messages=[
                {"role": "user", "content": "说'你好'"}
            ],
            max_tokens=10
        )
        print("✓ 聊天请求成功！")
        print(f"  回复: {response.choices[0].message.content}")
        print(f"  Token 使用: {response.usage.total_tokens}")
        print("\n🎉 API 完全正常，可以正常使用！")
        return True
    except Exception as e:
        error_str = str(e)
        print(f"❌ 聊天请求失败")
        
        if "insufficient_quota" in error_str or "quota" in error_str.lower():
            print("\n⚠️  配额不足错误")
            print("可能的原因:")
            print("  1. 账户余额不足")
            print("  2. API key 对应的账户没有充值")
            print("  3. 免费试用额度已用完")
            print("\n解决方案:")
            print("  1. 访问 https://platform.openai.com/account/billing")
            print("  2. 检查账户余额")
            print("  3. 添加付款方式并充值")
        elif "rate_limit" in error_str.lower():
            print("\n⚠️  速率限制")
            print("  请稍后重试")
        elif "invalid_api_key" in error_str.lower() or "authentication" in error_str.lower():
            print("\n❌ API Key 无效")
            print("  请检查 API Key 是否正确")
        else:
            print(f"\n错误详情: {error_str}")
        
        return False

if __name__ == "__main__":
    test_api_detailed()

