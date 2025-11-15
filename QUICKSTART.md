# Quick Start Guide

## 1. Install Dependencies

```bash
pip install -r requirements.txt
```

## 2. Configure Environment

```bash
cp .env.example .env
# Edit .env and add your:
# - OPENAI_API_KEY
# - WECHAT_WEBHOOK_URL
```

## 3. Test Run

```bash
python -m svt_assistant run-once
```

This will:
- Fetch the latest SVT Rapport episode
- Download subtitles
- Generate a bilingual summary
- Send to WeChat
- Save summary to `data/summaries/`

## 4. Run Scheduler

```bash
python -m svt_assistant scheduler
```

This runs continuously and processes news daily at the configured time.

## Troubleshooting

- **Missing svtplay-dl**: `brew install svtplay-dl`
- **Configuration errors**: Check `.env` file has all required values
- **API errors**: Verify OpenAI API key is valid
- **Webhook errors**: Test your WeChat webhook URL manually


