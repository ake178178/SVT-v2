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
try:
    import streamlit as st
    if hasattr(st, 'secrets'):
        # 从 Streamlit secrets 读取配置
        secrets = st.secrets
        # Streamlit secrets 是类似字典的对象
        secret_mapping = {
            'use_claude': 'USE_CLAUDE',
            'anthropic_api_key': 'ANTHROPIC_API_KEY',
            'anthropic_model': 'ANTHROPIC_MODEL',
            'openai_api_key': 'OPENAI_API_KEY',
            'openai_model': 'OPENAI_MODEL',
            'wechat_webhook_url': 'WECHAT_WEBHOOK_URL',
            'timezone': 'TIMEZONE',
            'daily_send_hour': 'DAILY_SEND_HOUR',
            'daily_send_minute': 'DAILY_SEND_MINUTE',
            'svt_rapport_url': 'SVT_RAPPORT_URL',
        }
        for secret_key, env_key in secret_mapping.items():
            try:
                if secret_key in secrets:
                    os.environ[env_key] = str(secrets[secret_key])
            except (AttributeError, KeyError):
                pass
except (ImportError, RuntimeError):
    # 不在 Streamlit 环境中，忽略
    pass


class Config:
    """Application configuration loaded from environment variables."""
    
    # AI API (支持 OpenAI 和 Claude)
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "")
    ANTHROPIC_MODEL: str = os.getenv("ANTHROPIC_MODEL", "claude-3-opus-20240229")
    USE_CLAUDE: bool = os.getenv("USE_CLAUDE", "false").lower() == "true"
    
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
        
        if cls.USE_CLAUDE:
            if not cls.ANTHROPIC_API_KEY:
                errors.append("ANTHROPIC_API_KEY is required when USE_CLAUDE=true")
        else:
            if not cls.OPENAI_API_KEY:
                errors.append("OPENAI_API_KEY is required when USE_CLAUDE=false")
        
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

