#!/bin/bash
# SVT Assistant 快速部署脚本

set -e

echo "=========================================="
echo "SVT Assistant 部署脚本"
echo "=========================================="

# 检查是否为 root 用户
if [ "$EUID" -ne 0 ]; then 
    echo "请使用 root 用户运行此脚本"
    exit 1
fi

# 1. 更新系统
echo "1. 更新系统..."
apt update && apt upgrade -y

# 2. 安装基础依赖
echo "2. 安装基础依赖..."
apt install -y python3 python3-pip python3-venv curl

# 3. 安装 svtplay-dl
echo "3. 安装 svtplay-dl..."
if ! command -v svtplay-dl &> /dev/null; then
    curl -L https://svtplay-dl.se/download/latest/svtplay-dl -o /usr/local/bin/svtplay-dl
    chmod a+rx /usr/local/bin/svtplay-dl
    echo "✓ svtplay-dl 安装完成"
else
    echo "✓ svtplay-dl 已安装"
fi

# 4. 创建应用目录
APP_DIR="/opt/svt-assistant"
echo "4. 创建应用目录: $APP_DIR"
mkdir -p $APP_DIR
cd $APP_DIR

# 5. 创建虚拟环境
echo "5. 创建 Python 虚拟环境..."
python3 -m venv venv
source venv/bin/activate

# 6. 安装 Python 依赖
echo "6. 安装 Python 依赖..."
if [ -f requirements.txt ]; then
    pip install --upgrade pip
    pip install -r requirements.txt
    echo "✓ 依赖安装完成"
else
    echo "⚠️  未找到 requirements.txt，请确保代码已上传"
fi

# 7. 创建 systemd 服务
echo "7. 创建 systemd 服务..."
cat > /etc/systemd/system/svt-assistant.service << EOF
[Unit]
Description=SVT Swedish News Study Assistant
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=$APP_DIR
Environment="PATH=$APP_DIR/venv/bin"
ExecStart=$APP_DIR/venv/bin/python -m svt_assistant scheduler
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF

# 8. 启用并启动服务
echo "8. 启用服务..."
systemctl daemon-reload
systemctl enable svt-assistant

echo ""
echo "=========================================="
echo "部署完成！"
echo "=========================================="
echo ""
echo "下一步:"
echo "1. 编辑配置文件: nano $APP_DIR/.env"
echo "2. 测试运行: cd $APP_DIR && source venv/bin/activate && python -m svt_assistant run-once"
echo "3. 启动服务: systemctl start svt-assistant"
echo "4. 查看状态: systemctl status svt-assistant"
echo "5. 查看日志: journalctl -u svt-assistant -f"
echo ""

