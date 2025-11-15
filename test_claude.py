"""测试 Claude API 连接"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from svt_assistant.config import config
from anthropic import Anthropic

def test_claude_api():
    """测试 Claude API"""
    print("=" * 70)
    print("Claude API 测试")
    print("=" * 70)
    
    # 检查配置
    if not config.USE_CLAUDE:
        print("❌ USE_CLAUDE 未设置为 true")
        return False
    
    if not config.ANTHROPIC_API_KEY:
        print("❌ ANTHROPIC_API_KEY 未配置")
        return False
    
    print(f"\n✓ 配置检查通过")
    print(f"  - USE_CLAUDE: {config.USE_CLAUDE}")
    print(f"  - API Key 长度: {len(config.ANTHROPIC_API_KEY)} 字符")
    print(f"  - API Key 前缀: {config.ANTHROPIC_API_KEY[:20]}...")
    print(f"  - 模型: {config.ANTHROPIC_MODEL}")
    
    # 初始化客户端
    try:
        client = Anthropic(api_key=config.ANTHROPIC_API_KEY)
        print("\n✓ Claude 客户端初始化成功")
    except Exception as e:
        print(f"❌ 客户端初始化失败: {e}")
        return False
    
    # 测试简单请求
    print("\n" + "-" * 70)
    print("测试聊天请求")
    print("-" * 70)
    
    try:
        print("发送测试消息...")
        response = client.messages.create(
            model=config.ANTHROPIC_MODEL,
            max_tokens=100,
            messages=[
                {
                    "role": "user",
                    "content": "请用一句话回复：你好！"
                }
            ]
        )
        
        reply = response.content[0].text
        usage = response.usage
        
        print(f"✓ 测试成功！")
        print(f"\n回复: {reply}")
        print(f"\nToken 使用:")
        print(f"  - 输入: {usage.input_tokens} tokens")
        print(f"  - 输出: {usage.output_tokens} tokens")
        print(f"  - 总计: {usage.input_tokens + usage.output_tokens} tokens")
        
        print("\n" + "=" * 70)
        print("🎉 Claude API 测试通过！可以正常使用。")
        print("=" * 70)
        return True
        
    except Exception as e:
        error_str = str(e)
        print(f"❌ 测试失败: {error_str}")
        
        if "authentication" in error_str.lower() or "invalid" in error_str.lower():
            print("\n⚠️  API Key 可能无效")
            print("  请检查 ANTHROPIC_API_KEY 是否正确")
        elif "rate_limit" in error_str.lower():
            print("\n⚠️  速率限制")
            print("  请稍后重试")
        elif "quota" in error_str.lower() or "billing" in error_str.lower():
            print("\n⚠️  配额或账单问题")
            print("  请检查 Anthropic 账户状态")
        else:
            print(f"\n错误详情: {error_str}")
        
        return False

if __name__ == "__main__":
    success = test_claude_api()
    sys.exit(0 if success else 1)

