"""全面测试程序各个组件是否正常工作"""

import sys
from pathlib import Path
from datetime import datetime

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

from svt_assistant.config import config
from svt_assistant.svt_client import SVTClient
from svt_assistant.subtitles_parser import SubtitleParser
from svt_assistant.summarizer import Summarizer
from svt_assistant.wechat_client import WeChatClient
from svt_assistant.state_store import StateStore


def print_section(title):
    """打印分节标题"""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def test_configuration():
    """测试配置"""
    print_section("1. 配置检查")
    
    try:
        config.validate()
        print("✓ 配置验证通过")
        print(f"  - OpenAI API Key: {'已配置' if config.OPENAI_API_KEY else '未配置'}")
        print(f"  - OpenAI Model: {config.OPENAI_MODEL}")
        print(f"  - WeChat Webhook: {'已配置' if config.WECHAT_WEBHOOK_URL else '未配置'}")
        print(f"  - 时区: {config.TIMEZONE}")
        print(f"  - 发送时间: {config.DAILY_SEND_HOUR:02d}:{config.DAILY_SEND_MINUTE:02d}")
        print(f"  - SVT URL: {config.SVT_RAPPORT_URL}")
        return True
    except ValueError as e:
        print(f"❌ 配置错误: {e}")
        return False


def test_directories():
    """测试目录创建"""
    print_section("2. 目录检查")
    
    try:
        config.ensure_directories()
        dirs = [
            ("数据根目录", config.DATA_ROOT),
            ("字幕目录", config.SUBTITLES_DIR),
            ("摘要目录", config.SUMMARIES_DIR),
            ("状态目录", config.STATE_DIR),
        ]
        
        for name, path in dirs:
            exists = path.exists()
            status = "✓" if exists else "✗"
            print(f"  {status} {name}: {path}")
        
        return True
    except Exception as e:
        print(f"❌ 目录创建失败: {e}")
        return False


def test_svt_client():
    """测试 SVT 客户端"""
    print_section("3. SVT 客户端测试")
    
    try:
        client = SVTClient()
        print("✓ SVT 客户端初始化成功")
        
        # 测试获取最新新闻链接
        print("\n正在获取最新新闻链接...")
        episode_url = client.find_latest_episode_url(config.SVT_RAPPORT_URL)
        
        if episode_url:
            print(f"✓ 找到最新新闻: {episode_url}")
            return True, episode_url
        else:
            print("⚠️  未找到最新新闻链接（可能是网络问题或页面结构变化）")
            return False, None
            
    except Exception as e:
        print(f"❌ SVT 客户端测试失败: {e}")
        return False, None


def test_subtitle_download(episode_url=None):
    """测试字幕下载"""
    print_section("4. 字幕下载测试")
    
    if not episode_url:
        print("⚠️  跳过：需要先获取新闻链接")
        return False, None
    
    try:
        client = SVTClient()
        print(f"正在下载字幕: {episode_url}")
        print("（这可能需要一些时间...）")
        
        subtitle_path = client.download_subtitles(episode_url)
        
        if subtitle_path and subtitle_path.exists():
            size = subtitle_path.stat().st_size
            print(f"✓ 字幕下载成功")
            print(f"  - 文件路径: {subtitle_path}")
            print(f"  - 文件大小: {size:,} 字节")
            return True, subtitle_path
        else:
            print("❌ 字幕下载失败")
            return False, None
            
    except Exception as e:
        print(f"❌ 字幕下载测试失败: {e}")
        return False, None


def test_subtitle_parsing(subtitle_path=None):
    """测试字幕解析"""
    print_section("5. 字幕解析测试")
    
    if not subtitle_path or not subtitle_path.exists():
        print("⚠️  跳过：需要先下载字幕文件")
        return False, None
    
    try:
        parser = SubtitleParser()
        print(f"正在解析字幕: {subtitle_path.name}")
        
        result = parser.parse(subtitle_path)
        text = result.get("text", "")
        segments = result.get("segments", [])
        
        if text:
            print(f"✓ 字幕解析成功")
            print(f"  - 文本长度: {len(text)} 字符")
            print(f"  - 段落数量: {len(segments)}")
            print(f"  - 文本预览: {text[:200]}...")
            return True, text
        else:
            print("❌ 未提取到文本内容")
            return False, None
            
    except Exception as e:
        print(f"❌ 字幕解析失败: {e}")
        return False, None


def test_openai_api():
    """测试 OpenAI API"""
    print_section("6. OpenAI API 测试")
    
    try:
        summarizer = Summarizer()
        print("✓ Summarizer 初始化成功")
        
        # 测试简单请求
        test_text = "Detta är en test. Sverige är ett land i Norden."
        print(f"\n测试文本: {test_text}")
        print("正在调用 OpenAI API...")
        
        summary = summarizer.summarize(
            test_text,
            "https://test.example.com",
            datetime.now().strftime("%Y-%m-%d")
        )
        
        items = summary.get("items", [])
        print(f"✓ API 调用成功")
        print(f"  - 生成摘要项: {len(items)} 个")
        
        if items:
            print("\n示例摘要:")
            for i, item in enumerate(items[:2], 1):
                print(f"  {i}. [SV] {item.get('sv', '')}")
                print(f"     [ZH] {item.get('zh', '')}")
        
        return True
        
    except Exception as e:
        error_msg = str(e)
        if "insufficient_quota" in error_msg or "quota" in error_msg.lower():
            print("⚠️  API 配额不足（需要充值）")
            print("  但 API 连接正常，充值后即可使用")
        elif "rate_limit" in error_msg.lower():
            print("⚠️  API 速率限制（请稍后重试）")
        else:
            print(f"❌ API 测试失败: {e}")
        return False


def test_wechat_sending():
    """测试 WeChat 发送"""
    print_section("7. WeChat 发送测试")
    
    try:
        client = WeChatClient()
        print("✓ WeChat 客户端初始化成功")
        print(f"  - Webhook URL: {client.webhook_url[:50]}...")
        
        # 创建测试摘要
        test_summary = {
            "date": datetime.now().strftime("%Y-%m-%d"),
            "source_url": "https://test.example.com",
            "items": [
                {"sv": "Detta är en test", "zh": "这是一个测试"},
                {"sv": "Programmet fungerar", "zh": "程序运行正常"}
            ]
        }
        
        print("\n发送测试消息...")
        success = client.send_summary(test_summary)
        
        if success:
            print("✓ 测试消息发送成功！")
            print("  请检查你的微信是否收到消息")
            return True
        else:
            print("❌ 消息发送失败")
            return False
            
    except Exception as e:
        print(f"❌ WeChat 测试失败: {e}")
        return False


def test_state_store():
    """测试状态存储"""
    print_section("8. 状态存储测试")
    
    try:
        store = StateStore()
        print("✓ StateStore 初始化成功")
        
        # 测试日期
        test_date = "2024-01-01"
        
        # 检查是否已处理
        is_processed = store.is_processed(test_date)
        print(f"  - {test_date} 是否已处理: {is_processed}")
        
        # 标记为已处理
        store.mark_processed(test_date)
        print(f"  - 标记 {test_date} 为已处理")
        
        # 再次检查
        is_processed_after = store.is_processed(test_date)
        print(f"  - {test_date} 现在是否已处理: {is_processed_after}")
        
        if is_processed_after:
            print("✓ 状态存储功能正常")
            return True
        else:
            print("❌ 状态存储功能异常")
            return False
            
    except Exception as e:
        print(f"❌ 状态存储测试失败: {e}")
        return False


def run_full_test():
    """运行完整测试流程"""
    print("\n" + "=" * 70)
    print("  SVT Swedish News Study Assistant - 完整测试")
    print("=" * 70)
    
    results = {}
    
    # 1. 配置检查
    results['config'] = test_configuration()
    if not results['config']:
        print("\n❌ 配置检查失败，请先修复配置问题")
        return
    
    # 2. 目录检查
    results['directories'] = test_directories()
    
    # 3. SVT 客户端测试
    results['svt'], episode_url = test_svt_client()
    
    # 4. 字幕下载测试（可选，需要网络和 svtplay-dl）
    if results['svt']:
        results['download'], subtitle_path = test_subtitle_download(episode_url)
        
        # 5. 字幕解析测试
        if results['download']:
            results['parsing'], text = test_subtitle_parsing(subtitle_path)
    else:
        results['download'] = False
        results['parsing'] = False
    
    # 6. OpenAI API 测试
    results['openai'] = test_openai_api()
    
    # 7. WeChat 发送测试
    results['wechat'] = test_wechat_sending()
    
    # 8. 状态存储测试
    results['state'] = test_state_store()
    
    # 总结
    print_section("测试总结")
    
    total = len(results)
    passed = sum(1 for v in results.values() if v)
    
    print(f"\n总计: {total} 项测试")
    print(f"通过: {passed} 项")
    print(f"失败: {total - passed} 项\n")
    
    for name, result in results.items():
        status = "✓" if result else "✗"
        name_cn = {
            'config': '配置检查',
            'directories': '目录检查',
            'svt': 'SVT 客户端',
            'download': '字幕下载',
            'parsing': '字幕解析',
            'openai': 'OpenAI API',
            'wechat': 'WeChat 发送',
            'state': '状态存储'
        }.get(name, name)
        print(f"  {status} {name_cn}")
    
    print("\n" + "=" * 70)
    
    if passed == total:
        print("🎉 所有测试通过！程序可以正常运行。")
        print("\n运行完整流程:")
        print("  python -m svt_assistant run-once")
    elif passed >= total - 1:
        print("⚠️  大部分测试通过，程序基本可用。")
        if not results.get('openai'):
            print("  提示: OpenAI API 需要账户有余额才能使用")
    else:
        print("❌ 部分测试失败，请检查上述错误信息。")
    
    print("=" * 70 + "\n")


if __name__ == "__main__":
    try:
        run_full_test()
    except KeyboardInterrupt:
        print("\n\n测试被用户中断")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ 测试过程中发生错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

