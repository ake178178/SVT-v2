# Streamlit Cloud 部署指南

## 快速部署步骤

### 1. 准备代码仓库

确保代码已推送到 GitHub 仓库。

### 2. 部署到 Streamlit Cloud

1. 访问 [Streamlit Cloud](https://streamlit.io/cloud)
2. 使用 GitHub 账号登录
3. 点击 "New app"
4. 选择你的仓库和分支
5. 设置主文件路径: `streamlit_app.py`
6. 点击 "Deploy"

### 3. 配置 Secrets

在 Streamlit Cloud 的 App settings 中，添加以下 Secrets:

```toml
[secrets]
USE_CLAUDE = "true"
ANTHROPIC_API_KEY = "sk-ant-api03-..."
WECHAT_WEBHOOK_URL = "https://sctapi.ftqq.com/..."
TIMEZONE = "Europe/Stockholm"
DAILY_SEND_HOUR = "12"
DAILY_SEND_MINUTE = "30"
SVT_RAPPORT_URL = "https://www.svtplay.se/video/eaky2q2/rapport"
```

### 4. 安装系统依赖

Streamlit Cloud 使用 `packages.txt` 来安装系统包。已创建该文件，包含 `svtplay-dl`。

如果 `svtplay-dl` 无法通过 packages.txt 安装，可以使用以下替代方案：

**方案 A: 使用 Python 包管理器安装**
```bash
# 在 requirements.txt 中添加（如果可用）
# 或使用 subprocess 在运行时安装
```

**方案 B: 修改代码使用在线 API**
- 使用 SVT Play 的 API 直接获取字幕
- 不依赖 svtplay-dl

### 5. 访问应用

部署完成后，访问 Streamlit Cloud 提供的 URL，例如:
```
https://your-app-name.streamlit.app
```

## 功能说明

Streamlit 应用提供以下功能:

1. **手动处理新闻** - 点击按钮立即处理今天的新闻
2. **查看历史摘要** - 浏览和下载历史摘要
3. **统计信息** - 查看处理统计和文件列表
4. **设置管理** - 查看当前配置

## 自动定时运行

Streamlit Cloud 本身不支持定时任务，但可以通过以下方式实现:

### 方案 1: 外部定时服务 (推荐)

使用免费的定时服务定期访问你的 Streamlit 应用:

1. **cron-job.org** (免费)
   - 注册账号
   - 创建定时任务
   - URL: `https://your-app.streamlit.app/?trigger=process`
   - 频率: 每天 12:30 (根据时区调整)

2. **UptimeRobot** (免费)
   - 可以设置定时 HTTP 请求
   - 类似 cron-job.org

3. **GitHub Actions** (免费)
   - 使用 GitHub Actions 定时触发
   - 通过 API 调用 Streamlit 应用

### 方案 2: 修改应用支持 URL 触发

在 `streamlit_app.py` 中添加 URL 参数检测:

```python
# 检查 URL 参数
query_params = st.query_params
if query_params.get("trigger") == "process":
    process_daily_news()
    st.success("处理完成")
```

然后外部服务可以访问:
```
https://your-app.streamlit.app/?trigger=process
```

## 注意事项

1. **文件存储**: Streamlit Cloud 的文件系统是临时的，重启后会丢失
   - 建议使用外部存储（如 GitHub、数据库）保存摘要
   - 或使用 Streamlit 的 session state

2. **svtplay-dl 安装**: 
   - Streamlit Cloud 可能无法安装系统包
   - 如果遇到问题，考虑使用 Python 实现的替代方案

3. **API 密钥安全**:
   - 始终使用 Streamlit Secrets 存储敏感信息
   - 不要将密钥提交到代码仓库

4. **资源限制**:
   - Streamlit Cloud 有资源限制
   - 长时间运行的任务可能会超时

## 故障排查

### 问题: svtplay-dl 未找到

**解决方案:**
1. 检查 `packages.txt` 是否正确
2. 考虑使用 Python 实现的替代方案
3. 或使用 SVT Play API 直接获取字幕

### 问题: 应用无法启动

**检查:**
1. 查看 Streamlit Cloud 的日志
2. 确认所有依赖已安装
3. 检查 Secrets 配置是否正确

### 问题: 处理失败

**检查:**
1. 查看应用中的错误信息
2. 确认 API 密钥有效
3. 检查网络连接

## 替代方案: 使用 GitHub Actions + Streamlit

如果 Streamlit Cloud 的限制太多，可以考虑:

1. 使用 GitHub Actions 定时运行处理任务
2. 将结果保存到 GitHub 仓库
3. 使用 Streamlit 应用仅用于查看和手动触发

这样结合了两者的优势:
- GitHub Actions: 可靠的定时任务
- Streamlit Cloud: 友好的用户界面

