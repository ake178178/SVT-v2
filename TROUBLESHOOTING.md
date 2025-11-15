# GitHub Actions 故障排查指南

## 常见问题及解决方案

### 问题 1: Workflow 运行失败 - Secrets 未配置

**错误信息:**
```
❌ 错误: ANTHROPIC_API_KEY 未设置
或
❌ 错误: WECHAT_WEBHOOK_URL 未设置
```

**解决方案:**
1. 访问: https://github.com/ake178178/SVT/settings/secrets/actions
2. 点击 "New repository secret"
3. 添加以下 Secrets:
   - `ANTHROPIC_API_KEY`
   - `WECHAT_WEBHOOK_URL`

### 问题 2: Python 模块导入失败

**错误信息:**
```
ModuleNotFoundError: No module named 'svt_assistant'
```

**解决方案:**
- 确保代码结构正确
- 检查 `svt_assistant/__init__.py` 是否存在
- 确保所有文件都已提交到仓库

### 问题 3: svtplay-dl 安装失败

**错误信息:**
```
svtplay-dl: command not found
```

**解决方案:**
- Workflow 已包含自动安装脚本
- 如果仍然失败，检查网络连接
- 查看 workflow 日志中的详细错误

### 问题 4: API 调用失败

**错误信息:**
```
Error code: 429 - insufficient_quota
或
Error code: 401 - authentication failed
```

**解决方案:**
1. 检查 API 密钥是否正确
2. 确认 API 账户有余额
3. 验证密钥是否有效

### 问题 5: 网络连接问题

**错误信息:**
```
ConnectionError
或
Timeout
```

**解决方案:**
- GitHub Actions 的网络环境通常很稳定
- 如果持续失败，可能是目标网站的问题
- 可以增加重试逻辑

## 查看详细日志

1. 进入 Actions 页面: https://github.com/ake178178/SVT/actions
2. 点击失败的 workflow run
3. 展开每个步骤查看详细日志
4. 查找错误信息

## 测试步骤

如果 workflow 失败，可以按以下步骤测试:

1. **检查 Secrets 配置**
   - 确认所有必需的 Secrets 都已添加
   - Secret 名称必须完全匹配（区分大小写）

2. **手动触发测试**
   - 在 Actions 页面点击 "Run workflow"
   - 查看运行日志

3. **本地测试**
   ```bash
   # 在本地运行，确保代码正常
   python -m svt_assistant run-once
   ```

4. **检查代码结构**
   - 确保所有文件都已提交
   - 检查 `.gitignore` 是否正确

## 获取帮助

如果问题仍然存在:

1. 查看完整的 workflow 日志
2. 检查每个步骤的输出
3. 确认所有依赖都已正确安装
4. 验证配置文件格式正确

