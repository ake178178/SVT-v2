# GitHub Actions 部署 - 快速开始

## 🚀 3 步完成部署

### 1️⃣ 推送代码到 GitHub

```bash
git init
git add .
git commit -m "Add SVT News Assistant with GitHub Actions"
git remote add origin https://github.com/your-username/your-repo.git
git push -u origin main
```

### 2️⃣ 配置 Secrets

在 GitHub 仓库: **Settings** → **Secrets and variables** → **Actions** → **New repository secret**

添加:
- `ANTHROPIC_API_KEY` = `sk-ant-api03-...`
- `WECHAT_WEBHOOK_URL` = `https://sctapi.ftqq.com/...`

### 3️⃣ 完成！

Workflow 会自动每天运行。在 **Actions** 标签页查看运行状态。

## ⏰ 运行时间

默认: 每天 11:30 UTC (对应 Stockholm 12:30-13:30)

修改: 编辑 `.github/workflows/daily-news.yml` 中的 cron 表达式

## 📊 查看结果

- **Actions 标签页** - 查看运行日志
- **Artifacts** - 下载生成的摘要文件
- **微信** - 自动收到消息

## 🔧 手动触发

Actions → Daily SVT News Processing → Run workflow

详细说明: 查看 `GITHUB_ACTIONS.md`

