# 部署指南

## 推荐部署方案

### 方案 1: 云服务器 (VPS) - ⭐ 最推荐

**优点:**
- 稳定可靠，24/7 运行
- 完全控制，易于调试
- 成本适中（$5-10/月）

**推荐服务商:**
- **DigitalOcean** - 简单易用，$6/月起
- **Vultr** - 性价比高，$2.5/月起
- **Linode** - 稳定可靠，$5/月起
- **AWS EC2** - 功能强大，按需付费
- **阿里云/腾讯云** - 国内访问快

**部署步骤:**

1. **购买并配置服务器**
   ```bash
   # 选择 Ubuntu 22.04 或 Debian 11
   # 最低配置: 1 CPU, 1GB RAM, 25GB SSD
   ```

2. **SSH 连接到服务器**
   ```bash
   ssh root@your-server-ip
   ```

3. **安装依赖**
   ```bash
   # 更新系统
   apt update && apt upgrade -y
   
   # 安装 Python 3.10+
   apt install python3 python3-pip python3-venv -y
   
   # 安装 svtplay-dl
   apt install svtplay-dl -y
   # 或使用 Homebrew (如果在 macOS 上)
   ```

4. **上传代码**
   ```bash
   # 方法1: 使用 git
   apt install git -y
   git clone your-repo-url
   cd svt_swe_news_assistant
   
   # 方法2: 使用 scp 上传
   # 在本地执行:
   # scp -r svt_swe_news_assistant root@your-server-ip:/root/
   ```

5. **配置环境**
   ```bash
   cd svt_swe_news_assistant
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   
   # 配置 .env 文件
   nano .env
   # 填入所有配置项
   ```

6. **使用 systemd 创建服务** (推荐)
   ```bash
   # 创建服务文件
   sudo nano /etc/systemd/system/svt-assistant.service
   ```
   
   内容:
   ```ini
   [Unit]
   Description=SVT Swedish News Study Assistant
   After=network.target
   
   [Service]
   Type=simple
   User=root
   WorkingDirectory=/root/svt_swe_news_assistant
   Environment="PATH=/root/svt_swe_news_assistant/venv/bin"
   ExecStart=/root/svt_swe_news_assistant/venv/bin/python -m svt_assistant scheduler
   Restart=always
   RestartSec=10
   
   [Install]
   WantedBy=multi-user.target
   ```
   
   启动服务:
   ```bash
   sudo systemctl daemon-reload
   sudo systemctl enable svt-assistant
   sudo systemctl start svt-assistant
   sudo systemctl status svt-assistant
   ```

7. **查看日志**
   ```bash
   # 查看服务日志
   sudo journalctl -u svt-assistant -f
   
   # 查看应用日志
   tail -f data/app.log
   ```

---

### 方案 2: 使用 Cron (更简单)

如果不想运行持续服务，可以使用系统 cron:

1. **测试运行**
   ```bash
   cd /root/svt_swe_news_assistant
   source venv/bin/activate
   python -m svt_assistant run-once
   ```

2. **配置 Cron**
   ```bash
   crontab -e
   ```
   
   添加（每天 12:30 运行，根据时区调整）:
   ```cron
   # 设置时区为 Europe/Stockholm
   TZ=Europe/Stockholm
   
   # 每天 12:30 运行
   30 12 * * * cd /root/svt_swe_news_assistant && /root/svt_swe_news_assistant/venv/bin/python -m svt_assistant run-once >> /var/log/svt-assistant.log 2>&1
   ```

---

### 方案 3: GitHub Actions (免费，但有限制)

**优点:**
- 完全免费
- 无需维护服务器

**缺点:**
- 需要公开代码（或使用私有仓库）
- 运行时间有限制
- 需要配置 secrets

**步骤:**

1. **创建 `.github/workflows/daily-news.yml`**
   ```yaml
   name: Daily SVT News
   
   on:
     schedule:
       # 每天 12:30 UTC (对应 Stockholm 13:30)
       - cron: '30 11 * * *'
     workflow_dispatch:  # 允许手动触发
   
   jobs:
     process-news:
       runs-on: ubuntu-latest
       steps:
         - uses: actions/checkout@v3
         
         - name: Set up Python
           uses: actions/setup-python@v4
           with:
             python-version: '3.10'
         
         - name: Install dependencies
           run: |
             sudo apt-get update
             sudo apt-get install -y svtplay-dl
             pip install -r requirements.txt
         
         - name: Configure environment
           run: |
             echo "USE_CLAUDE=true" >> .env
             echo "ANTHROPIC_API_KEY=${{ secrets.ANTHROPIC_API_KEY }}" >> .env
             echo "WECHAT_WEBHOOK_URL=${{ secrets.WECHAT_WEBHOOK_URL }}" >> .env
             echo "TIMEZONE=Europe/Stockholm" >> .env
             echo "DAILY_SEND_HOUR=12" >> .env
             echo "DAILY_SEND_MINUTE=30" >> .env
         
         - name: Run news processing
           run: python -m svt_assistant run-once
   ```

2. **在 GitHub 仓库设置 Secrets**
   - Settings → Secrets and variables → Actions
   - 添加: `ANTHROPIC_API_KEY`, `WECHAT_WEBHOOK_URL`

---

### 方案 4: Docker 容器化部署

**创建 Dockerfile:**
```dockerfile
FROM python:3.10-slim

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    svtplay-dl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# 复制依赖文件
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY . .

# 运行
CMD ["python", "-m", "svt_assistant", "scheduler"]
```

**使用 docker-compose:**
```yaml
version: '3.8'

services:
  svt-assistant:
    build: .
    container_name: svt-assistant
    restart: unless-stopped
    env_file:
      - .env
    volumes:
      - ./data:/app/data
    environment:
      - TZ=Europe/Stockholm
```

**部署:**
```bash
docker-compose up -d
```

---

### 方案 5: 本地电脑 (如果 24 小时开机)

如果您的 Mac/PC 24 小时开机，可以直接在本地运行:

1. **使用 launchd (macOS)**
   ```bash
   # 创建 plist 文件
   nano ~/Library/LaunchAgents/com.svt.assistant.plist
   ```
   
   内容:
   ```xml
   <?xml version="1.0" encoding="UTF-8"?>
   <!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
   <plist version="1.0">
   <dict>
       <key>Label</key>
       <string>com.svt.assistant</string>
       <key>ProgramArguments</key>
       <array>
           <string>/usr/local/bin/python3</string>
           <string>-m</string>
           <string>svt_assistant</string>
           <string>scheduler</string>
       </array>
       <key>WorkingDirectory</key>
       <string>/Users/simon/Documents/Project_T/svt_swe_news_assistant</string>
       <key>RunAtLoad</key>
       <true/>
       <key>KeepAlive</key>
       <true/>
   </dict>
   </plist>
   ```
   
   加载:
   ```bash
   launchctl load ~/Library/LaunchAgents/com.svt.assistant.plist
   ```

2. **或使用 cron (macOS/Linux)**
   ```bash
   crontab -e
   # 添加定时任务
   ```

---

## 推荐方案对比

| 方案 | 成本 | 可靠性 | 易用性 | 推荐度 |
|------|------|--------|--------|--------|
| 云服务器 (VPS) | $5-10/月 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| Cron (VPS) | $5-10/月 | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| GitHub Actions | 免费 | ⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ |
| Docker | $5-10/月 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐ |
| 本地电脑 | 免费 | ⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐ |

## 最佳实践建议

1. **使用云服务器 + systemd 服务** (最推荐)
   - 稳定可靠
   - 易于监控和维护
   - 成本合理

2. **设置监控和告警**
   - 监控服务状态
   - 设置邮件/微信通知（如果失败）

3. **定期备份**
   - 备份 `.env` 配置文件
   - 备份 `data/` 目录

4. **日志管理**
   - 定期清理旧日志
   - 使用 logrotate

## 快速部署脚本

创建 `deploy.sh` 用于快速部署到服务器:

```bash
#!/bin/bash
# 快速部署脚本

echo "开始部署 SVT Assistant..."

# 1. 更新系统
apt update && apt upgrade -y

# 2. 安装依赖
apt install -y python3 python3-pip python3-venv git svtplay-dl

# 3. 克隆代码（或上传）
# git clone your-repo-url
# cd svt_swe_news_assistant

# 4. 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 5. 安装 Python 依赖
pip install -r requirements.txt

# 6. 配置 .env（需要手动填写）
echo "请编辑 .env 文件配置 API keys"

# 7. 测试运行
python -m svt_assistant run-once

echo "部署完成！"
```

## 故障排查

如果程序停止运行:

1. **检查服务状态**
   ```bash
   sudo systemctl status svt-assistant
   ```

2. **查看日志**
   ```bash
   sudo journalctl -u svt-assistant -n 100
   tail -f data/app.log
   ```

3. **手动测试**
   ```bash
   cd /path/to/svt_swe_news_assistant
   source venv/bin/activate
   python -m svt_assistant run-once
   ```

4. **重启服务**
   ```bash
   sudo systemctl restart svt-assistant
   ```

