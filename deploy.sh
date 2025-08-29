#!/bin/bash

# Amazon Sale Bot デプロイメントスクリプト
# 使用方法: ./deploy.sh [環境]
# 環境: dev (開発環境), prod (本番環境)

# 設定
APP_NAME="amazon_sale_bot"
APP_DIR="/home/ubuntu/amazon_sale_bot"
VENV_DIR="${APP_DIR}/venv"
LOG_DIR="${APP_DIR}/logs"
SYSTEMD_SERVICE_NAME="amazon-sale-bot"

# 引数チェック
ENV=${1:-dev}
if [ "$ENV" != "dev" ] && [ "$ENV" != "prod" ]; then
    echo "エラー: 環境は 'dev' または 'prod' を指定してください"
    exit 1
fi

echo "=== Amazon Sale Bot デプロイメント ($ENV) ==="

# 必要なディレクトリを作成
mkdir -p "$LOG_DIR"
mkdir -p "${APP_DIR}/temp"

# 仮想環境のセットアップ
if [ ! -d "$VENV_DIR" ]; then
    echo "仮想環境を作成しています..."
    python3 -m venv "$VENV_DIR"
fi

# 依存関係のインストール
echo "依存関係をインストールしています..."
"$VENV_DIR/bin/pip" install -r "${APP_DIR}/requirements.txt"

# 環境設定
if [ "$ENV" == "prod" ]; then
    # 本番環境用の.envファイルをコピー
    if [ -f "${APP_DIR}/.env.prod" ]; then
        cp "${APP_DIR}/.env.prod" "${APP_DIR}/.env"
        echo "本番環境用の設定を適用しました"
    else
        echo "警告: .env.prodファイルが見つかりません"
    fi
else
    # 開発環境用の.envファイルをコピー
    if [ -f "${APP_DIR}/.env.dev" ]; then
        cp "${APP_DIR}/.env.dev" "${APP_DIR}/.env"
        echo "開発環境用の設定を適用しました"
    else
        echo "警告: .env.devファイルが見つかりません"
    fi
fi

# 実行権限の付与
chmod +x "${APP_DIR}/main.py"
chmod +x "${APP_DIR}/tests.py"

# テストの実行
echo "テストを実行しています..."
"$VENV_DIR/bin/python" "${APP_DIR}/tests.py"
if [ $? -ne 0 ]; then
    echo "エラー: テストに失敗しました"
    exit 1
fi

# systemdサービスの設定（本番環境のみ）
if [ "$ENV" == "prod" ]; then
    echo "systemdサービスを設定しています..."
    
    # サービス定義ファイルの作成
    cat > "/tmp/${SYSTEMD_SERVICE_NAME}.service" << EOF
[Unit]
Description=Amazon Sale Bot Service
After=network.target

[Service]
User=ubuntu
WorkingDirectory=${APP_DIR}
ExecStart=${VENV_DIR}/bin/python ${APP_DIR}/main.py run
Restart=always
RestartSec=10
StandardOutput=syslog
StandardError=syslog
SyslogIdentifier=${SYSTEMD_SERVICE_NAME}
Environment="PYTHONUNBUFFERED=1"

[Install]
WantedBy=multi-user.target
EOF
    
    # サービス定義ファイルのインストール
    sudo mv "/tmp/${SYSTEMD_SERVICE_NAME}.service" "/etc/systemd/system/${SYSTEMD_SERVICE_NAME}.service"
    sudo systemctl daemon-reload
    
    # サービスの有効化と起動
    sudo systemctl enable "${SYSTEMD_SERVICE_NAME}"
    sudo systemctl restart "${SYSTEMD_SERVICE_NAME}"
    
    echo "サービスを起動しました"
    sudo systemctl status "${SYSTEMD_SERVICE_NAME}"
else
    echo "開発環境ではサービスは設定されません"
fi

echo "=== デプロイメント完了 ==="
echo "アプリケーションは ${APP_DIR} にデプロイされました"

if [ "$ENV" == "dev" ]; then
    echo "開発環境での実行方法:"
    echo "  cd ${APP_DIR}"
    echo "  ${VENV_DIR}/bin/python main.py run"
fi

