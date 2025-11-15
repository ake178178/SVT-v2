"""测试 OpenAI API 连接并显示可用模型列表"""

import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

from svt_assistant.config import config
from openai import OpenAI

def test_openai_connection():
    """测试 OpenAI API 连接"""
    print("=" * 60)
    print("OpenAI API 连接测试")
    print("=" * 60)
    
    # 检查 API Key
    if not config.OPENAI_API_KEY:
        print("❌ 错误: OPENAI_API_KEY 未配置")
        print("请在 .env 文件中设置 OPENAI_API_KEY")
        return False
    
    # 检查 API Key 格式
    if not config.OPENAI_API_KEY.startswith("sk-"):
        print(f"⚠️  警告: API Key 格式可能不正确 (应以 'sk-' 开头)")
        print(f"当前 Key 前缀: {config.OPENAI_API_KEY[:10]}...")
    
    print(f"\n✓ API Key 已配置 (长度: {len(config.OPENAI_API_KEY)} 字符)")
    print(f"✓ 当前模型: {config.OPENAI_MODEL}")
    
    # 初始化客户端
    try:
        client = OpenAI(api_key=config.OPENAI_API_KEY)
        print("\n正在测试 API 连接...")
        
        # 测试简单请求
        response = client.models.list()
        print("✓ API 连接成功！\n")
        
        return True, client
        
    except Exception as e:
        print(f"\n❌ API 连接失败: {e}")
        return False, None


def list_available_models(client):
    """列出可用的模型"""
    print("=" * 60)
    print("可用模型列表")
    print("=" * 60)
    
    try:
        models = client.models.list()
        
        # 分类模型
        chat_models = []
        embedding_models = []
        other_models = []
        
        for model in models.data:
            model_id = model.id
            if "gpt" in model_id.lower() or "o1" in model_id.lower():
                chat_models.append(model_id)
            elif "embedding" in model_id.lower() or "text-embedding" in model_id.lower():
                embedding_models.append(model_id)
            else:
                other_models.append(model_id)
        
        # 显示聊天模型（推荐用于本项目）
        print("\n【聊天模型 (推荐用于新闻摘要)】")
        print("-" * 60)
        chat_models.sort()
        for model in chat_models:
            # 标记当前使用的模型
            marker = " ← 当前使用" if model == config.OPENAI_MODEL else ""
            print(f"  • {model}{marker}")
        
        # 显示嵌入模型
        if embedding_models:
            print("\n【嵌入模型】")
            print("-" * 60)
            embedding_models.sort()
            for model in embedding_models:
                print(f"  • {model}")
        
        # 显示其他模型
        if other_models:
            print("\n【其他模型】")
            print("-" * 60)
            other_models.sort()
            for model in other_models[:10]:  # 只显示前10个
                print(f"  • {model}")
            if len(other_models) > 10:
                print(f"  ... 还有 {len(other_models) - 10} 个模型")
        
        print(f"\n总计: {len(models.data)} 个可用模型")
        
        # 推荐模型
        print("\n" + "=" * 60)
        print("推荐模型 (按性价比排序)")
        print("=" * 60)
        recommendations = [
            ("gpt-4o-mini", "性价比最高，适合日常使用（当前使用）"),
            ("gpt-4o", "功能强大，适合复杂任务"),
            ("gpt-4-turbo", "平衡性能和成本"),
            ("gpt-3.5-turbo", "快速且经济"),
            ("o1-preview", "推理能力强，但成本较高"),
            ("o1-mini", "推理能力好，成本适中"),
        ]
        
        for model, desc in recommendations:
            available = "✓" if model in chat_models else "✗"
            current = " ← 当前" if model == config.OPENAI_MODEL else ""
            print(f"  {available} {model:20s} - {desc}{current}")
        
    except Exception as e:
        print(f"❌ 获取模型列表失败: {e}")


def test_chat_completion(client, model=None):
    """测试聊天完成功能"""
    if model is None:
        model = config.OPENAI_MODEL
    
    print("\n" + "=" * 60)
    print(f"测试聊天完成功能 (模型: {model})")
    print("=" * 60)
    
    try:
        print("\n发送测试请求...")
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "你是一个有用的助手。"},
                {"role": "user", "content": "请用一句话回复：你好！"}
            ],
            max_tokens=50,
            temperature=0.7
        )
        
        reply = response.choices[0].message.content
        usage = response.usage
        
        print(f"✓ 测试成功！")
        print(f"\n回复: {reply}")
        print(f"\nToken 使用:")
        print(f"  - 提示词: {usage.prompt_tokens} tokens")
        print(f"  - 完成: {usage.completion_tokens} tokens")
        print(f"  - 总计: {usage.total_tokens} tokens")
        
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False


def main():
    """主函数"""
    print("\n")
    
    # 测试连接
    success, client = test_openai_connection()
    
    if not success:
        print("\n请检查:")
        print("1. API Key 是否正确")
        print("2. 网络连接是否正常")
        print("3. OpenAI 账户是否有余额")
        sys.exit(1)
    
    # 列出模型
    list_available_models(client)
    
    # 测试聊天完成
    test_chat_completion(client)
    
    print("\n" + "=" * 60)
    print("测试完成！")
    print("=" * 60)
    print("\n提示: 如需更改模型，请在 .env 文件中设置 OPENAI_MODEL")
    print("例如: OPENAI_MODEL=gpt-4o\n")


if __name__ == "__main__":
    main()

