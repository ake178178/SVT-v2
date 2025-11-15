#!/bin/bash
# GitHub 仓库初始化脚本

echo "=== GitHub 仓库初始化 ==="
echo ""

# 检查是否已初始化 git
if [ ! -d .git ]; then
    echo "初始化 Git 仓库..."
    git init
    echo "✓ Git 仓库已初始化"
else
    echo "✓ Git 仓库已存在"
fi

# 添加所有文件
echo ""
echo "添加文件到 Git..."
git add .

# 检查是否有更改
if git diff --staged --quiet; then
    echo "⚠️  没有需要提交的更改"
else
    echo "提交更改..."
    git commit -m "Add SVT News Assistant with GitHub Actions workflow"
    echo "✓ 更改已提交"
fi

echo ""
echo "=== 下一步 ==="
echo ""
echo "1. 在 GitHub 创建新仓库（如果还没有）"
echo "2. 添加远程仓库:"
echo "   git remote add origin https://github.com/your-username/your-repo.git"
echo ""
echo "3. 推送代码:"
echo "   git push -u origin main"
echo ""
echo "4. 在 GitHub 仓库配置 Secrets:"
echo "   Settings → Secrets and variables → Actions → New repository secret"
echo "   - ANTHROPIC_API_KEY"
echo "   - WECHAT_WEBHOOK_URL"
echo ""
echo "5. 在 Actions 标签页手动触发一次测试"
echo ""
echo "完成！Workflow 会自动每天运行。"
