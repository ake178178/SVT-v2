"""Streamlit web interface for SVT Swedish News Study Assistant"""

import streamlit as st
import json
import sys
from pathlib import Path
from datetime import datetime
import subprocess

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

from svt_assistant.config import config
from svt_assistant.state_store import StateStore
from svt_assistant.main import process_daily_news

st.set_page_config(
    page_title="SVT Swedish News Assistant",
    page_icon="📺",
    layout="wide"
)

# 初始化
config.ensure_directories()
state_store = StateStore()

# 标题
st.title("📺 SVT Swedish News Study Assistant")
st.markdown("每日自动获取 SVT Rapport 新闻，生成双语摘要并发送到微信")

# 侧边栏 - 配置信息
with st.sidebar:
    st.header("⚙️ 配置状态")
    
    # API 配置
    if config.USE_DEEPSEEK:
        st.success("✅ 使用 DeepSeek API")
        st.caption(f"模型: {config.DEEPSEEK_MODEL}")
    elif config.USE_CLAUDE:
        st.success("✅ 使用 Claude API")
        st.caption(f"模型: {config.ANTHROPIC_MODEL}")
    else:
        st.info("ℹ️ 使用 OpenAI API")
        st.caption(f"模型: {config.OPENAI_MODEL}")
    
    # WeChat 配置
    if config.WECHAT_WEBHOOK_URL:
        st.success("✅ WeChat 已配置")
    else:
        st.error("❌ WeChat 未配置")
    
    # 发送时间
    st.info(f"⏰ 定时发送: {config.DAILY_SEND_HOUR:02d}:{config.DAILY_SEND_MINUTE:02d} ({config.TIMEZONE})")
    
    st.divider()
    
    # 处理状态
    today = datetime.now().strftime("%Y-%m-%d")
    is_processed = state_store.is_processed(today)
    if is_processed:
        st.success(f"✅ 今天 ({today}) 已处理")
    else:
        st.warning(f"⚠️ 今天 ({today}) 未处理")
    
    # 已处理日期列表
    processed_dates = sorted(state_store.get_processed_dates(), reverse=True)
    if processed_dates:
        st.subheader("已处理日期")
        for date in processed_dates[:10]:
            st.caption(f"✓ {date}")

# 主界面
tab1, tab2, tab3, tab4 = st.tabs(["📰 处理新闻", "📚 历史摘要", "📊 统计信息", "⚙️ 设置"])

# Tab 1: 处理新闻
with tab1:
    st.header("手动处理新闻")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("""
        **功能说明:**
        - 获取最新的 SVT Rapport 新闻
        - 下载瑞典语字幕
        - 使用 AI 生成双语摘要
        - 发送到微信
        """)
    
    with col2:
        if st.button("🚀 立即处理", type="primary", use_container_width=True):
            with st.spinner("正在处理新闻，请稍候..."):
                try:
                    # 运行处理
                    result = process_daily_news()
                    
                    if result:
                        st.success("✅ 处理成功！")
                        st.balloons()
                        
                        # 显示最新摘要
                        summary_path = config.SUMMARIES_DIR / f"{today}.json"
                        if summary_path.exists():
                            summary = json.loads(summary_path.read_text())
                            st.json(summary)
                    else:
                        st.error("❌ 处理失败，请查看日志")
                        
                except Exception as e:
                    st.error(f"❌ 错误: {str(e)}")
                    st.exception(e)
    
    # 显示今天的摘要（如果已处理）
    summary_path = config.SUMMARIES_DIR / f"{today}.json"
    if summary_path.exists():
        st.divider()
        st.subheader(f"今天的摘要 ({today})")
        
        with open(summary_path, 'r', encoding='utf-8') as f:
            summary = json.load(f)
        
        items = summary.get("items", [])
        
        # 分类显示
        domestic_items = [item for item in items if item.get("category", "").lower() == "domestic"]
        international_items = [item for item in items if item.get("category", "").lower() == "international"]
        
        if domestic_items:
            st.markdown("### 📰 国内新闻 (Sverige)")
            for i, item in enumerate(domestic_items, 1):
                with st.expander(f"{i}. {item.get('sv', '')[:50]}..."):
                    st.markdown(f"**瑞典语:**\n{item.get('sv', '')}")
                    st.markdown(f"**中文:**\n{item.get('zh', '')}")
        
        if international_items:
            st.markdown("### 🌍 国际新闻 (Utrikes)")
            for i, item in enumerate(international_items, 1):
                with st.expander(f"{i}. {item.get('sv', '')[:50]}..."):
                    st.markdown(f"**瑞典语:**\n{item.get('sv', '')}")
                    st.markdown(f"**中文:**\n{item.get('zh', '')}")

# Tab 2: 历史摘要
with tab2:
    st.header("历史摘要")
    
    # 获取所有摘要文件
    summary_files = sorted(config.SUMMARIES_DIR.glob("*.json"), reverse=True)
    
    if summary_files:
        # 日期选择器
        dates = [f.stem for f in summary_files]
        selected_date = st.selectbox("选择日期", dates)
        
        if selected_date:
            summary_path = config.SUMMARIES_DIR / f"{selected_date}.json"
            with open(summary_path, 'r', encoding='utf-8') as f:
                summary = json.load(f)
            
            st.markdown(f"### {selected_date} 的摘要")
            st.json(summary)
            
            # 下载按钮
            summary_json = json.dumps(summary, ensure_ascii=False, indent=2)
            st.download_button(
                label="📥 下载 JSON",
                data=summary_json,
                file_name=f"summary-{selected_date}.json",
                mime="application/json"
            )
    else:
        st.info("暂无历史摘要")

# Tab 3: 统计信息
with tab3:
    st.header("统计信息")
    
    col1, col2, col3 = st.columns(3)
    
    # 统计摘要数量
    summary_count = len(list(config.SUMMARIES_DIR.glob("*.json")))
    with col1:
        st.metric("总摘要数", summary_count)
    
    # 统计字幕数量
    subtitle_count = len(list(config.SUBTITLES_DIR.glob("*.srt")))
    with col2:
        st.metric("字幕文件数", subtitle_count)
    
    # 已处理日期数
    processed_count = len(state_store.get_processed_dates())
    with col3:
        st.metric("已处理日期", processed_count)
    
    st.divider()
    
    # 文件列表
    st.subheader("文件列表")
    
    st.markdown("#### 摘要文件")
    summary_files = sorted(config.SUMMARIES_DIR.glob("*.json"), reverse=True)
    for f in summary_files[:10]:
        size = f.stat().st_size
        st.caption(f"📄 {f.name} ({size:,} bytes)")
    
    st.markdown("#### 字幕文件")
    subtitle_files = sorted(config.SUBTITLES_DIR.glob("*.srt"), reverse=True)
    for f in subtitle_files[:10]:
        size = f.stat().st_size
        st.caption(f"📝 {f.name} ({size:,} bytes)")

# Tab 4: 设置
with tab4:
    st.header("设置")
    
    st.markdown("""
    ### 环境变量配置
    
    在 Streamlit Cloud 中，需要在 Secrets 中配置以下环境变量:
    
    ```toml
    [secrets]
    USE_DEEPSEEK = "true"
    DEEPSEEK_API_KEY = "your-api-key"
    DEEPSEEK_MODEL = "deepseek-chat"
    DEEPSEEK_BASE_URL = "https://api.deepseek.com"
    WECHAT_WEBHOOK_URL = "your-webhook-url"
    TIMEZONE = "Europe/Stockholm"
    DAILY_SEND_HOUR = "12"
    DAILY_SEND_MINUTE = "30"
    ```
    
    ### 当前配置
    """)
    
    st.json({
        "USE_DEEPSEEK": config.USE_DEEPSEEK,
        "USE_CLAUDE": config.USE_CLAUDE,
        "DEEPSEEK_MODEL": config.DEEPSEEK_MODEL if config.USE_DEEPSEEK else None,
        "ANTHROPIC_MODEL": config.ANTHROPIC_MODEL if config.USE_CLAUDE else None,
        "OPENAI_MODEL": config.OPENAI_MODEL if not config.USE_CLAUDE and not config.USE_DEEPSEEK else None,
        "TIMEZONE": config.TIMEZONE,
        "DAILY_SEND_HOUR": config.DAILY_SEND_HOUR,
        "DAILY_SEND_MINUTE": config.DAILY_SEND_MINUTE,
        "SVT_RAPPORT_URL": config.SVT_RAPPORT_URL,
    })
    
    # 清除状态按钮
    st.divider()
    st.subheader("管理操作")
    
    if st.button("🗑️ 清除今天的处理状态", type="secondary"):
        if state_store.is_processed(today):
            # 这里需要添加清除方法
            st.warning("功能开发中...")
        else:
            st.info("今天尚未处理")

# 页脚
st.divider()
st.caption("💡 提示: 使用 Streamlit Cloud 时，程序不会自动定时运行。需要手动点击'立即处理'按钮，或使用外部定时服务（如 cron-job.org）定期访问此页面。")

