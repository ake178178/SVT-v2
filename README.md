# SVT Swedish News Study Assistant

A production-ready application that automatically fetches daily Swedish news from SVT Rapport, downloads subtitles, summarizes the content into bilingual (Swedish-Chinese) learning points, and sends them to WeChat.

## Features

- 🔄 **Automated Daily Processing**: Fetches the latest SVT Rapport episode every day
- 📝 **Subtitle Extraction**: Downloads and parses Swedish subtitles (SRT/VTT/JSON)
- 🤖 **AI Summarization**: Uses OpenAI to create concise bilingual summaries
- 💬 **WeChat Integration**: Sends formatted messages via webhook
- ⏰ **Smart Scheduling**: Runs at configured time, avoids duplicates
- 📊 **State Management**: Tracks processed dates to prevent re-processing

## Installation

### Prerequisites

- Python 3.10 or higher
- `svtplay-dl` installed (for subtitle download):
  ```bash
  brew install svtplay-dl
  ```

### Setup

1. **Clone or navigate to the project directory:**
   ```bash
   cd svt_swe_news_assistant
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
   
   Or using Poetry (if preferred):
   ```bash
   poetry install
   ```

3. **Configure environment:**
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` and fill in:
   - `OPENAI_API_KEY`: Your OpenAI API key
   - `WECHAT_WEBHOOK_URL`: Your WeChat webhook URL
   - `DAILY_SEND_HOUR` and `DAILY_SEND_MINUTE`: When to send (default: 12:30)
   - `TIMEZONE`: Your timezone (default: Europe/Stockholm)

## Usage

### Manual Single Run

Process today's news once:

```bash
python -m svt_assistant run-once
```

### Continuous Scheduler

Run the scheduler to process news daily at the configured time:

```bash
python -m svt_assistant scheduler
```

### Using Cron (Alternative)

If you prefer using system cron instead of the internal scheduler:

```bash
# Edit crontab
crontab -e

# Add this line (runs daily at 12:30 Stockholm time)
30 12 * * * cd /path/to/svt_swe_news_assistant && /usr/bin/python3 -m svt_assistant run-once >> /path/to/logs/cron.log 2>&1
```

## Project Structure

```
svt_swe_news_assistant/
├── svt_assistant/
│   ├── __init__.py
│   ├── config.py              # Configuration management
│   ├── svt_client.py          # SVT scraping & subtitle download
│   ├── subtitles_parser.py    # Subtitle parsing (SRT/VTT/JSON)
│   ├── summarizer.py          # OpenAI summarization
│   ├── wechat_client.py       # WeChat webhook client
│   ├── state_store.py         # State management
│   ├── scheduler.py           # APScheduler setup
│   └── main.py                # Main orchestration & CLI
├── data/
│   ├── subtitles/             # Downloaded subtitle files
│   ├── summaries/             # Generated summaries (JSON)
│   ├── state/                 # State tracking files
│   └── app.log                # Application logs
├── tests/                     # Unit tests
├── pyproject.toml
├── requirements.txt
├── .env.example
└── README.md
```

## Configuration

### Environment Variables

| Variable | Description | Required | Default |
|----------|-------------|----------|---------|
| `OPENAI_API_KEY` | OpenAI API key | Yes | - |
| `WECHAT_WEBHOOK_URL` | WeChat webhook URL | Yes | - |
| `OPENAI_MODEL` | OpenAI model to use | No | `gpt-4o-mini` |
| `TIMEZONE` | Timezone for scheduling | No | `Europe/Stockholm` |
| `DAILY_SEND_HOUR` | Hour to send (0-23) | No | `12` |
| `DAILY_SEND_MINUTE` | Minute to send (0-59) | No | `30` |
| `SVT_RAPPORT_URL` | SVT Rapport page URL | No | Default URL |

## WeChat Webhook Setup

The app supports multiple webhook formats. Configure your webhook URL in `.env`:

1. **WeChat Work (WeCom)**: Use the webhook URL from your WeChat Work group
2. **Third-party bridge**: Use any HTTP webhook that forwards to WeChat

The app will try multiple formats:
- JSON with `{"text": "..."}`
- Markdown format
- Plain text POST

## Output Format

### Summary JSON

Summaries are saved in `data/summaries/YYYY-MM-DD.json`:

```json
{
  "date": "2024-11-02",
  "source_url": "https://www.svtplay.se/video/...",
  "items": [
    {
      "sv": "Sverige går med i Nato",
      "zh": "瑞典加入北约"
    },
    ...
  ]
}
```

### WeChat Message Format

```
【瑞典语新闻学习 – 2024-11-02】

1) [SV] Sverige går med i Nato
   [ZH] 瑞典加入北约

2) [SV] ...
   [ZH] ...

来源: SVT Rapport
https://www.svtplay.se/video/...
```

## Error Handling

The application handles various error scenarios:

- **No new episode**: Logs warning and optionally sends fallback message
- **Subtitle download failure**: Logs error, skips processing
- **API failures**: Logs error, saves partial data if available
- **Network errors**: Retries and logs appropriately
- **Already processed**: Skips to avoid duplicates

## Testing

Run tests:

```bash
pytest tests/
```

## Logging

Logs are written to:
- Console (stdout)
- `data/app.log` file

Log levels: INFO, WARNING, ERROR

## Troubleshooting

### `svtplay-dl` not found

Install it:
```bash
brew install svtplay-dl
```

### Subtitle download fails

- Check network connection
- Verify SVT Play URL is accessible
- Check if video has subtitles available

### OpenAI API errors

- Verify API key is correct
- Check API quota/limits
- Ensure model name is valid

### WeChat webhook not working

- Verify webhook URL is correct
- Test webhook manually with curl
- Check webhook format requirements

## License

MIT License

## Contributing

Contributions welcome! Please open an issue or submit a pull request.


