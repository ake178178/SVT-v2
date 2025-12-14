"""Configuration management for SVT Assistant."""

import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

# Load .env file from project root
project_root = Path(__file__).parent.parent
env_path = project_root / ".env"
load_dotenv(env_path)

# Streamlit Cloud: 从 Streamlit secrets 加载配置
# 只在真正的 Streamlit 运行时环境中加载（避免在 CLI 或 GitHub Actions 中触发）
try:
    import streamlit as st
    # 捕获所有可能的 Streamlit 异常，包括 StreamlitSecretNotFoundError
    try:
        from streamlit.errors import StreamlitSecretNotFoundError
    except ImportError:
        # 旧版本的 streamlit 可能没有这个异常类
        StreamlitSecretNotFoundError = Exception
    
    # 尝试访问 secrets，如果不在 Streamlit 环境中会抛出异常
    try:
        secrets = st.secrets
        # Streamlit secrets 是类似字典的对象
        secret_mapping = {
            'use_claude': 'USE_CLAUDE',
            'use_deepseek': 'USE_DEEPSEEK',
            'anthropic_api_key': 'ANTHROPIC_API_KEY',
            'anthropic_model': 'ANTHROPIC_MODEL',
            'openai_api_key': 'OPENAI_API_KEY',
            'openai_model': 'OPENAI_MODEL',
            'deepseek_api_key': 'DEEPSEEK_API_KEY',
            'deepseek_model': 'DEEPSEEK_MODEL',
            'deepseek_base_url': 'DEEPSEEK_BASE_URL',
            'wechat_webhook_url': 'WECHAT_WEBHOOK_URL',
            'timezone': 'TIMEZONE',
            'daily_send_hour': 'DAILY_SEND_HOUR',
            'daily_send_minute': 'DAILY_SEND_MINUTE',
            'svt_rapport_url': 'SVT_RAPPORT_URL',
        }
        for secret_key, env_key in secret_mapping.items():
            try:
                # 使用 getattr 而不是 in 操作符，避免触发 secrets 解析
                if hasattr(secrets, secret_key):
                    value = getattr(secrets, secret_key, None)
                    if value is not None:
                        os.environ[env_key] = str(value)
            except (AttributeError, KeyError, Exception):
                pass
    except (StreamlitSecretNotFoundError, RuntimeError, AttributeError, Exception):
        # 如果不在 Streamlit 运行时环境中，忽略所有异常
        # 这包括 StreamlitSecretNotFoundError 和其他运行时错误
        pass
except (ImportError, RuntimeError, AttributeError):
    # streamlit 模块不存在或无法导入，忽略
    pass


class Config:
    """Application configuration loaded from environment variables."""
    
    # AI API (支持 OpenAI、Claude 和 DeepSeek)
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "")
    ANTHROPIC_MODEL: str = os.getenv("ANTHROPIC_MODEL", "claude-3-opus-20240229")
    USE_CLAUDE: bool = os.getenv("USE_CLAUDE", "false").lower() == "true"
    
    # DeepSeek API (兼容 OpenAI 格式)
    DEEPSEEK_API_KEY: str = os.getenv("DEEPSEEK_API_KEY", "")
    DEEPSEEK_MODEL: str = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")
    DEEPSEEK_BASE_URL: str = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
    USE_DEEPSEEK: bool = os.getenv("USE_DEEPSEEK", "false").lower() == "true"
    
    # WeChat Webhook
    WECHAT_WEBHOOK_URL: str = os.getenv("WECHAT_WEBHOOK_URL", "")
    
    # Scheduling
    TIMEZONE: str = os.getenv("TIMEZONE", "Europe/Stockholm")
    DAILY_SEND_HOUR: int = int(os.getenv("DAILY_SEND_HOUR", "12"))
    DAILY_SEND_MINUTE: int = int(os.getenv("DAILY_SEND_MINUTE", "30"))
    
    # SVT URLs
    SVT_RAPPORT_URL: str = os.getenv("SVT_RAPPORT_URL", "https://www.svtplay.se/video/eaky2q2/rapport")
    
    # Data directories
    DATA_ROOT: Path = project_root / "data"
    SUBTITLES_DIR: Path = DATA_ROOT / "subtitles"
    SUMMARIES_DIR: Path = DATA_ROOT / "summaries"
    STATE_DIR: Path = DATA_ROOT / "state"
    
    @classmethod
    def validate(cls) -> None:
        """Validate that required configuration is present."""
        errors = []
        
        if cls.USE_DEEPSEEK:
            if not cls.DEEPSEEK_API_KEY:
                errors.append("DEEPSEEK_API_KEY is required when USE_DEEPSEEK=true")
        elif cls.USE_CLAUDE:
            if not cls.ANTHROPIC_API_KEY:
                errors.append("ANTHROPIC_API_KEY is required when USE_CLAUDE=true")
        else:
            if not cls.OPENAI_API_KEY:
                errors.append("OPENAI_API_KEY is required when USE_CLAUDE=false and USE_DEEPSEEK=false")
        
        if not cls.WECHAT_WEBHOOK_URL:
            errors.append("WECHAT_WEBHOOK_URL is required")
        
        if errors:
            raise ValueError(f"Configuration errors: {', '.join(errors)}")
    
    @classmethod
    def ensure_directories(cls) -> None:
        """Ensure all data directories exist."""
        cls.SUBTITLES_DIR.mkdir(parents=True, exist_ok=True)
        cls.SUMMARIES_DIR.mkdir(parents=True, exist_ok=True)
        cls.STATE_DIR.mkdir(parents=True, exist_ok=True)


# Global config instance
config = Config()

