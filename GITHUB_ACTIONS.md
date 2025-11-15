# GitHub Actions 部署指南

## 🚀 使用 GitHub Actions 每天自动运行

GitHub Actions 是免费的 CI/CD 服务，可以定时运行你的脚本。

## 快速设置

### 步骤 1: 推送代码到 GitHub

```bash
cd /Users/simon/Documents/Project_T/svt_swe_news_assistant

# 初始化 git（如果还没有）
git init

# 添加所有文件
git add .

# 提交
git commit -m "Initial commit: SVT News Assistant with GitHub Actions"

# 添加远程仓库（替换为你的仓库 URL）
git remote add origin https://github.com/your-username/svt-news-assistant.git

# 推送代码
git push -u origin main
```

### 步骤 2: 配置 GitHub Secrets

在 GitHub 仓库中设置 Secrets:

1. 进入仓库页面
2. 点击 **Settings** → **Secrets and variables** → **Actions**
3. 点击 **New repository secret**
4. 添加以下 Secrets:

| Secret 名称 | 值 | 说明 |
|------------|-----|------|
| `ANTHROPIC_API_KEY` | `sk-ant-api03-...` | Claude API 密钥 |
| `WECHAT_WEBHOOK_URL` | `https://sctapi.ftqq.com/...` | WeChat Webhook URL |
| `USE_CLAUDE` | `true` | 使用 Claude API（可选） |
| `TIMEZONE` | `Europe/Stockholm` | 时区（可选） |
| `DAILY_SEND_HOUR` | `12` | 发送小时（可选） |
| `DAILY_SEND_MINUTE` | `30` | 发送分钟（可选） |

### 步骤 3: 验证 Workflow

1. 进入仓库的 **Actions** 标签页
2. 点击左侧的 **Daily SVT News Processing**
3. 点击 **Run workflow** 手动触发一次测试
4. 查看运行日志，确认一切正常

## ⏰ 定时设置

Workflow 已配置为每天自动运行。Cron 表达式说明:

```yaml
schedule:
  - cron: '30 11 * * *'  # 每天 11:30 UTC
```

**时间换算:**
- UTC 11:30 = Stockholm 12:30 (标准时间)
- UTC 11:30 = Stockholm 13:30 (夏令时)

**修改运行时间:**

编辑 `.github/workflows/daily-news.yml`，修改 cron 表达式:

```yaml
# 每天 00:00 UTC (对应 Stockholm 01:00 或 02:00)
- cron: '0 0 * * *'

# 每天 12:00 UTC (对应 Stockholm 13:00 或 14:00)
- cron: '0 12 * * *'

# 每 6 小时运行一次
- cron: '0 */6 * * *'
```

**Cron 格式说明:**
```
分钟 小时 日 月 星期
*    *   *  *  *
│    │   │  │  │
│    │   │  │  └── 星期 (0-7, 0和7都表示周日)
│    │   │  └───── 月 (1-12)
│    │   └──────── 日 (1-31)
│    └──────────── 小时 (0-23)
└───────────────── 分钟 (0-59)
```

## 📊 查看运行结果

### 在 GitHub 上查看

1. 进入仓库的 **Actions** 标签页
2. 点击最新的 workflow run
3. 查看运行日志和结果

### 下载生成的摘要

1. 在 workflow run 页面
2. 滚动到底部的 **Artifacts** 部分
3. 下载 `summary-xxx` 文件
4. 解压查看 JSON 摘要文件

### 自动提交到仓库（可选）

Workflow 已配置为自动将摘要提交回仓库（如果成功）。这样你可以:

- 在仓库中直接查看历史摘要
- 使用 Git 历史追踪所有处理记录

## 🔧 故障排查

### 问题: Workflow 没有运行

**检查:**
1. 确认 workflow 文件在 `.github/workflows/` 目录
2. 检查文件语法是否正确（YAML 格式）
3. 确认仓库已启用 GitHub Actions

**解决:**
- 在 Actions 标签页查看是否有错误提示
- 检查 workflow 文件语法

### 问题: Secrets 未找到

**检查:**
1. 进入 Settings → Secrets and variables → Actions
2. 确认所有必需的 Secrets 都已添加
3. Secret 名称必须完全匹配（区分大小写）

### 问题: svtplay-dl 安装失败

**解决:**
- Workflow 已包含自动安装脚本
- 如果仍然失败，检查网络连接
- 查看 workflow 日志中的详细错误信息

### 问题: API 调用失败

**检查:**
1. 确认 API 密钥正确
2. 检查 API 账户是否有余额
3. 查看 workflow 日志中的错误信息

## 📝 手动触发

除了定时运行，你也可以手动触发:

1. 进入 **Actions** 标签页
2. 选择 **Daily SVT News Processing**
3. 点击 **Run workflow**
4. 选择分支，点击 **Run workflow**

## 💡 最佳实践

1. **定期检查运行状态**
   - 每周检查一次 Actions 运行情况
   - 设置邮件通知（在 GitHub Settings 中）

2. **保存重要数据**
   - 摘要会自动保存为 Artifacts
   - 可以配置自动提交到仓库

3. **监控资源使用**
   - GitHub Actions 免费额度: 2000 分钟/月
   - 每次运行约 2-5 分钟，足够使用

4. **备份配置**
   - 将 `.env.example` 提交到仓库
   - 不要提交包含真实密钥的 `.env` 文件

## 🎯 优势

✅ **完全免费** - GitHub Actions 免费额度足够使用  
✅ **自动运行** - 无需维护服务器  
✅ **易于监控** - 在 GitHub 上直接查看运行状态  
✅ **版本控制** - 所有代码和配置都在 Git 中  
✅ **灵活配置** - 可以轻松修改运行时间和频率  

## 📚 相关资源

- [GitHub Actions 文档](https://docs.github.com/en/actions)
- [Cron 表达式生成器](https://crontab.guru/)
- [GitHub Actions 限制](https://docs.github.com/en/actions/learn-github-actions/usage-limits-billing-and-administration)

