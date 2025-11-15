# Streamlit Cloud 快速部署指南

## 🚀 5 分钟快速部署

### 步骤 1: 推送代码到 GitHub

```bash
cd /Users/simon/Documents/Project_T/svt_swe_news_assistant
git init  # 如果还没有初始化
git add .
git commit -m "Add Streamlit interface for SVT News Assistant"
git remote add origin https://github.com/your-username/your-repo.git
git push -u origin main
```

### 步骤 2: 部署到 Streamlit Cloud

1. 访问 [https://streamlit.io/cloud](https://streamlit.io/cloud)
2. 使用 GitHub 账号登录
3. 点击 **"New app"**
4. 填写信息:
   - **Repository**: 选择你的仓库
   - **Branch**: `main` 或 `master`
   - **Main file path**: `streamlit_app.py`
5. 点击 **"Deploy"**

### 步骤 3: 配置 Secrets

部署后，在 App settings → Secrets 中添加:

```toml
[secrets]
use_claude = "true"
anthropic_api_key = "sk-ant-api03-..."
wechat_webhook_url = "https://sctapi.ftqq.com/..."
timezone = "Europe/Stockholm"
daily_send_hour = "12"
daily_send_minute = "30"
svt_rapport_url = "https://www.svtplay.se/video/eaky2q2/rapport"
```

### 步骤 4: 访问应用

部署完成后，访问 Streamlit Cloud 提供的 URL，例如:
```
https://your-app-name.streamlit.app
```

## ⚠️ 重要提示

### 关于 svtplay-dl

Streamlit Cloud 可能无法安装 `svtplay-dl`（系统包）。如果遇到问题:

**临时解决方案**: 在 Streamlit 应用中添加安装脚本:

```python
# 在 streamlit_app.py 开头添加
import subprocess
import sys

try:
    subprocess.run(['svtplay-dl', '--version'], check=True, capture_output=True)
except (subprocess.CalledProcessError, FileNotFoundError):
    st.warning("⚠️ svtplay-dl 未安装，正在尝试安装...")
    # 尝试安装
    subprocess.run([sys.executable, '-m', 'pip', 'install', 'svtplay-dl'], check=False)
```

或者考虑使用 Python 实现的替代方案。

### 关于定时任务

Streamlit Cloud **不支持自动定时任务**。要实现每天自动运行:

**方案 1: 使用外部定时服务** (推荐)

1. 注册 [cron-job.org](https://cron-job.org) (免费)
2. 创建定时任务:
   - URL: `https://your-app.streamlit.app/?trigger=process`
   - 频率: 每天 12:30 (根据时区调整)
   - 方法: GET

**方案 2: 使用 GitHub Actions**

使用 `.github/workflows/daily-news.yml` 中已配置的 GitHub Actions。

## 📱 应用功能

部署后，你可以:

- ✅ **手动处理新闻** - 点击按钮立即处理
- ✅ **查看历史摘要** - 浏览所有历史摘要
- ✅ **统计信息** - 查看处理统计
- ✅ **设置管理** - 查看当前配置

## 🔧 故障排查

### 问题: 应用无法启动

1. 查看 Streamlit Cloud 的日志
2. 检查 `requirements.txt` 是否正确
3. 确认 Secrets 配置正确

### 问题: svtplay-dl 未找到

1. 检查 `packages.txt` 文件
2. 查看应用日志中的错误信息
3. 考虑使用替代方案

### 问题: API 调用失败

1. 检查 Secrets 中的 API 密钥是否正确
2. 确认 API 账户有余额
3. 查看应用中的错误信息

## 📝 下一步

部署成功后:

1. 测试手动处理功能
2. 设置外部定时服务（如 cron-job.org）
3. 定期检查应用运行状态

