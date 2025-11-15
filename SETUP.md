# 安装和配置说明

## ✅ 安装状态

程序已成功安装！所有依赖包都已就绪。

## ⚙️ 配置步骤

### 1. 编辑 .env 文件

```bash
cd /Users/simon/Documents/Project_T/svt_swe_news_assistant
nano .env  # 或使用你喜欢的编辑器
```

### 2. 配置必需的参数

在 `.env` 文件中设置以下值：

```bash
# OpenAI API 密钥（必需）
OPENAI_API_KEY=sk-your-actual-api-key-here

# WeChat Webhook URL（必需）
WECHAT_WEBHOOK_URL=https://your-actual-webhook-url-here

# 其他配置（可选，已有默认值）
OPENAI_MODEL=gpt-4o-mini
TIMEZONE=Europe/Stockholm
DAILY_SEND_HOUR=12
DAILY_SEND_MINUTE=30
```

### 3. 获取 OpenAI API Key

1. 访问 https://platform.openai.com/api-keys
2. 登录你的账户
3. 创建新的 API key
4. 复制并粘贴到 `.env` 文件中

### 4. 获取 WeChat Webhook URL

根据你使用的 WeChat 集成方式：

**选项 A: WeChat Work (企业微信)**
- 在企业微信群中添加机器人
- 获取 webhook URL

**选项 B: 第三方桥接服务**
- 使用支持 HTTP webhook 的 WeChat 机器人服务
- 获取 webhook URL

### 5. 验证配置

运行测试：

```bash
python -m svt_assistant run-once
```

如果配置正确，程序将：
1. 获取最新的 SVT Rapport 新闻
2. 下载瑞典语字幕
3. 使用 OpenAI 生成双语摘要
4. 发送到 WeChat

## 🚀 运行方式

### 单次运行（测试）

```bash
python -m svt_assistant run-once
```

### 定时运行（后台服务）

```bash
python -m svt_assistant scheduler
```

这将每天在配置的时间（默认 12:30）自动运行。

### 使用 Cron（替代方案）

```bash
crontab -e
```

添加：
```
30 12 * * * cd /Users/simon/Documents/Project_T/svt_swe_news_assistant && /Users/simon/miniconda3/bin/python -m svt_assistant run-once >> /tmp/svt_assistant.log 2>&1
```

## 📁 数据文件位置

- 字幕文件: `data/subtitles/YYYY-MM-DD.srt`
- 摘要文件: `data/summaries/YYYY-MM-DD.json`
- 状态文件: `data/state/processed_dates.json`
- 日志文件: `data/app.log`

## ❓ 常见问题

**Q: 提示 "OPENAI_API_KEY is required"**
A: 检查 `.env` 文件中的 `OPENAI_API_KEY` 是否已正确设置

**Q: 提示 "WECHAT_WEBHOOK_URL is required"**
A: 检查 `.env` 文件中的 `WECHAT_WEBHOOK_URL` 是否已正确设置

**Q: svtplay-dl 未找到**
A: 运行 `brew install svtplay-dl` 安装

**Q: 字幕下载失败**
A: 检查网络连接和 SVT Play 网站是否可访问

## 📝 下一步

配置完成后，运行 `python -m svt_assistant run-once` 进行测试！

