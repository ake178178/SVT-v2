"""WeChat webhook client for sending messages."""

import logging
from datetime import datetime
from typing import Dict, Optional

import requests

from .config import config

logger = logging.getLogger(__name__)


class WeChatClient:
    """Client for sending messages to WeChat via webhook."""
    
    def __init__(self):
        self.webhook_url = config.WECHAT_WEBHOOK_URL
    
    def send_summary(self, summary: Dict) -> bool:
        """
        Send summary to WeChat.
        
        Args:
            summary: Summary dictionary with date, source_url, and items
            
        Returns:
            True if successful, False otherwise
        """
        try:
            message = self._format_message(summary)
            return self._send_message(message)
        except Exception as e:
            logger.error(f"Error sending to WeChat: {e}")
            return False
    
    def _format_message(self, summary: Dict) -> str:
        """Format summary as a WeChat message."""
        date = summary.get("date", datetime.now().strftime("%Y-%m-%d"))
        items = summary.get("items", [])
        source_url = summary.get("source_url", "")
        
        lines = [
            f"【瑞典语新闻学习 – {date}】",
            ""
        ]
        
        # 分类新闻
        domestic_items = [item for item in items if item.get("category", "").lower() == "domestic"]
        international_items = [item for item in items if item.get("category", "").lower() == "international"]
        uncategorized_items = [item for item in items if item.get("category", "").lower() not in ["domestic", "international"]]
        
        # 国内新闻
        if domestic_items:
            lines.append("📰 国内新闻 (Sverige)")
            lines.append("-" * 40)
            for i, item in enumerate(domestic_items, 1):
                sv_text = item.get("sv", "")
                zh_text = item.get("zh", "")
                lines.append(f"{i}. [SV] {sv_text}")
                lines.append(f"   [ZH] {zh_text}")
                lines.append("")
        
        # 国际新闻
        if international_items:
            lines.append("🌍 国际新闻 (Utrikes)")
            lines.append("-" * 40)
            start_num = len(domestic_items) + 1
            for i, item in enumerate(international_items, 1):
                sv_text = item.get("sv", "")
                zh_text = item.get("zh", "")
                lines.append(f"{start_num + i - 1}. [SV] {sv_text}")
                lines.append(f"   [ZH] {zh_text}")
                lines.append("")
        
        # 未分类新闻
        if uncategorized_items:
            lines.append("📋 其他新闻")
            lines.append("-" * 40)
            start_num = len(domestic_items) + len(international_items) + 1
            for i, item in enumerate(uncategorized_items, 1):
                sv_text = item.get("sv", "")
                zh_text = item.get("zh", "")
                lines.append(f"{start_num + i - 1}. [SV] {sv_text}")
                lines.append(f"   [ZH] {zh_text}")
                lines.append("")
        
        lines.extend([
            f"来源: SVT Rapport",
            source_url
        ])
        
        return "\n".join(lines)
    
    def _send_message(self, message: str) -> bool:
        """
        Send message to WeChat webhook.
        Supports multiple formats including Server酱 (ServerChan).
        
        Args:
            message: Message text to send
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Check if this is a Server酱 (ServerChan) webhook
            # Server酱 URL format: https://sctapi.ftqq.com/xxx.send
            if "sctapi.ftqq.com" in self.webhook_url:
                # Server酱 format: POST with title and desp
                response = requests.post(
                    self.webhook_url,
                    data={
                        "title": "瑞典语新闻学习",
                        "desp": message
                    },
                    timeout=10
                )
            else:
                # Try other webhook formats
                # Format 1: Simple POST with text in body
                response = requests.post(
                    self.webhook_url,
                    json={"text": message},
                    timeout=10
                )
                
                # If that fails, try format 2: markdown format
                if response.status_code != 200:
                    response = requests.post(
                        self.webhook_url,
                        json={
                            "msgtype": "markdown",
                            "markdown": {
                                "content": message
                            }
                        },
                        timeout=10
                    )
                
                # If that fails, try format 3: plain text POST
                if response.status_code != 200:
                    response = requests.post(
                        self.webhook_url,
                        data=message.encode("utf-8"),
                        headers={"Content-Type": "text/plain; charset=utf-8"},
                        timeout=10
                    )
            
            response.raise_for_status()
            logger.info("Message sent to WeChat successfully")
            return True
            
        except requests.RequestException as e:
            logger.error(f"Failed to send to WeChat: {e}")
            if hasattr(e, 'response') and e.response is not None:
                logger.error(f"Response: {e.response.text}")
            return False


