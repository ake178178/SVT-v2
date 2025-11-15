# 程序测试指南

## 快速测试

运行完整测试套件：

```bash
python test_program.py
```

这将测试所有组件：
1. ✅ 配置检查
2. ✅ 目录检查
3. ✅ SVT 客户端（获取新闻链接）
4. ✅ 字幕下载
5. ✅ 字幕解析
6. ⚠️  OpenAI API（需要账户有余额）
7. ✅ WeChat 发送
8. ✅ 状态存储

## 测试结果说明

### ✅ 通过的测试

- **配置检查**: 所有必需的配置项都已正确设置
- **目录检查**: 数据目录已创建
- **SVT 客户端**: 成功连接到 SVT Play 并获取新闻链接
- **字幕下载**: 成功下载了今天的新闻字幕（26KB）
- **字幕解析**: 成功解析字幕，提取了 15,872 字符的文本
- **WeChat 发送**: 测试消息已成功发送到微信
- **状态存储**: 状态管理功能正常

### ⚠️ 需要注意

- **OpenAI API**: 账户配额不足，需要充值后才能使用
  - API 连接正常
  - 充值后即可正常工作

## 单项测试

### 1. 测试 OpenAI API

```bash
python test_openai.py
```

这将：
- 测试 API 连接
- 显示所有可用模型列表
- 测试聊天完成功能

### 2. 测试完整流程（需要 OpenAI 账户有余额）

```bash
python -m svt_assistant run-once
```

这将执行完整流程：
1. 获取最新新闻
2. 下载字幕
3. 解析字幕
4. 生成摘要（需要 OpenAI）
5. 发送到微信

## 测试检查清单

在运行完整程序前，确保：

- [x] 配置已设置（`.env` 文件）
- [x] 依赖已安装（`pip install -r requirements.txt`）
- [x] `svtplay-dl` 已安装（`brew install svtplay-dl`）
- [x] OpenAI API Key 已配置
- [x] WeChat Webhook URL 已配置
- [ ] OpenAI 账户有余额（可选，用于生成摘要）

## 当前测试状态

根据最新测试结果：

```
✓ 配置检查        - 通过
✓ 目录检查        - 通过
✓ SVT 客户端      - 通过
✓ 字幕下载        - 通过（已下载今天的字幕）
✓ 字幕解析        - 通过（15,872 字符）
✗ OpenAI API      - 配额不足（需要充值）
✓ WeChat 发送     - 通过（测试消息已发送）
✓ 状态存储        - 通过
```

**总体状态**: 7/8 项通过 ✅

## 下一步

1. **充值 OpenAI 账户**（如果还没有）
   - 访问: https://platform.openai.com/account/billing
   - 添加付款方式并充值

2. **运行完整测试**
   ```bash
   python test_program.py
   ```

3. **运行完整流程**
   ```bash
   python -m svt_assistant run-once
   ```

4. **启动定时任务**（可选）
   ```bash
   python -m svt_assistant scheduler
   ```

## 故障排除

### 如果字幕下载失败

- 检查网络连接
- 确认 `svtplay-dl` 已安装: `which svtplay-dl`
- 检查 SVT Play 网站是否可访问

### 如果 OpenAI API 失败

- 检查 API Key 是否正确
- 确认账户有余额
- 检查网络连接

### 如果 WeChat 发送失败

- 检查 Webhook URL 是否正确
- 测试 Webhook URL 是否有效
- 检查网络连接

## 测试文件说明

- `test_program.py` - 完整组件测试
- `test_openai.py` - OpenAI API 测试和模型列表

