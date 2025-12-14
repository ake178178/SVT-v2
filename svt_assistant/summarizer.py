"""AI-based summarizer for creating bilingual Swedish-Chinese summaries.
Supports OpenAI, Claude (Anthropic), and DeepSeek APIs."""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

from .config import config

logger = logging.getLogger(__name__)

# 根据配置选择 API
if config.USE_DEEPSEEK:
    from openai import OpenAI
elif config.USE_CLAUDE:
    from anthropic import Anthropic
else:
    from openai import OpenAI


class Summarizer:
    """Summarizer using AI API (OpenAI, Claude, or DeepSeek) to create bilingual summaries."""
    
    def __init__(self):
        if config.USE_DEEPSEEK:
            self.client = OpenAI(
                api_key=config.DEEPSEEK_API_KEY,
                base_url=config.DEEPSEEK_BASE_URL
            )
            self.model = config.DEEPSEEK_MODEL
            self.api_type = "deepseek"
        elif config.USE_CLAUDE:
            self.client = Anthropic(api_key=config.ANTHROPIC_API_KEY)
            self.model = config.ANTHROPIC_MODEL
            self.api_type = "claude"
        else:
            self.client = OpenAI(api_key=config.OPENAI_API_KEY)
            self.model = config.OPENAI_MODEL
            self.api_type = "openai"
    
    def summarize(self, swedish_text: str, source_url: str, date: str) -> Dict:
        """
        Summarize Swedish text into bilingual Swedish-Chinese bullet points.
        
        Args:
            swedish_text: Plain Swedish text from subtitles
            source_url: URL of the source video
            date: Date string (YYYY-MM-DD)
            
        Returns:
            Dictionary with summary data
        """
        try:
            prompt = self._create_prompt(swedish_text)
            
            if self.api_type == "claude":
                logger.info("Calling Claude API for summarization...")
                response = self.client.messages.create(
                    model=self.model,
                    max_tokens=4096,
                    temperature=0.3,
                    system="You are a helpful assistant that summarizes Swedish news into detailed bilingual (Swedish-Chinese) learning content. Always respond with valid JSON only, no additional text. Provide detailed descriptions (2-3 sentences) for each news item, and classify them as domestic or international.",
                    messages=[
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ]
                )
                content = response.content[0].text
            else:
                # OpenAI 和 DeepSeek 使用相同的 API 格式
                api_name = "DeepSeek" if self.api_type == "deepseek" else "OpenAI"
                logger.info(f"Calling {api_name} API for summarization...")
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {
                            "role": "system",
                            "content": "You are a helpful assistant that summarizes Swedish news into concise bilingual (Swedish-Chinese) learning points. Always respond with valid JSON."
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    temperature=0.3,
                    response_format={"type": "json_object"}
                )
                content = response.choices[0].message.content
            
            # Parse JSON response
            summary_data = json.loads(content)
            
            # Ensure the structure matches our expected format
            result = {
                "date": date,
                "source_url": source_url,
                "items": summary_data.get("items", [])
            }
            
            logger.info(f"Generated {len(result['items'])} summary items using {self.api_type}")
            return result
            
        except Exception as e:
            logger.error(f"Error during summarization: {e}")
            raise
    
    def _create_prompt(self, swedish_text: str) -> str:
        """Create the prompt for AI API."""
        return f"""Analyze the following Swedish news text and create a detailed bilingual summary.

Requirements:
1. Identify 8-15 key news topics/items (more content, not just brief points)
2. Classify each news item as either:
   - "domestic" (Sverige/inrikes - Swedish domestic news)
   - "international" (utrikes - international news)
3. For each item, provide:
   - Category: "domestic" or "international"
   - A detailed Swedish description (2-3 sentences, suitable for language learning)
   - A detailed Chinese translation (2-3 sentences, providing context and details)
4. Include more specific details: who, what, when, where, why
5. Keep Swedish text clear and educational with sufficient context
6. Ensure Chinese translations are accurate, natural, and informative
7. Organize items by category (domestic first, then international)

Swedish news text:
{swedish_text[:12000]}

Respond with JSON in this exact format:
{{
  "items": [
    {{
      "category": "domestic" or "international",
      "sv": "Detailed Swedish description (2-3 sentences with context)",
      "zh": "Detailed Chinese translation (2-3 sentences with context)"
    }}
  ]
}}"""

    def save_summary(self, summary: Dict, output_path: Optional[Path] = None) -> Path:
        """
        Save summary to JSON file.
        
        Args:
            summary: Summary dictionary
            output_path: Optional output path. If None, uses default location.
            
        Returns:
            Path to saved file
        """
        if output_path is None:
            date = summary.get("date", datetime.now().strftime("%Y-%m-%d"))
            output_path = config.SUMMARIES_DIR / f"{date}.json"
        
        output_path.write_text(
            json.dumps(summary, ensure_ascii=False, indent=2),
            encoding="utf-8"
        )
        
        logger.info(f"Summary saved to: {output_path}")
        return output_path

