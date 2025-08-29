# Amazon セール・特価アラート BOT

## 概要

Amazon セール・特価アラート BOT は、Amazon の商品価格を監視し、セールや特価情報を自動的にX（Twitter）に投稿するシステムです。このBOTを使用することで、以下のことが可能になります：

- Amazon商品の価格を定期的に監視
- 価格が大幅に下落した商品や特価セール中の商品を検出
- 魅力的なツイート文と画像を自動生成
- X（Twitter）に自動投稿してアフィリエイト収益を獲得

## 主な機能

- **価格監視機能**: Amazon Product Advertising APIを使用して商品価格を定期的に監視
- **セール検出**: 設定した割引率や価格条件に基づいてセール商品を検出
- **自動ツイート**: 検出したセール情報をX（Twitter）に自動投稿
- **画像生成**: セール情報付きの画像を自動生成
- **アフィリエイトリンク**: Amazonアソシエイトのアフィリエイトリンクを自動生成
- **スケジューリング**: 定期的な価格チェックとツイート投稿のスケジューリング
- **データベース管理**: 商品情報、価格履歴、ツイート履歴の管理

## システム要件

- Python 3.8以上
- Amazon Product Advertising API アクセス権
- X（Twitter）API アクセス権
- Amazonアソシエイトアカウント

## インストール方法

1. リポジトリをクローン
   ```
   git clone https://github.com/yourusername/amazon-sale-bot.git
   cd amazon-sale-bot
   ```

2. 仮想環境を作成してアクティベート
   ```
   python -m venv venv
   source venv/bin/activate  # Linuxの場合
   venv\Scripts\activate     # Windowsの場合
   ```

3. 依存パッケージをインストール
   ```
   pip install -r requirements.txt
   ```

4. 環境変数を設定
   ```
   cp .env.example .env
   ```
   `.env`ファイルを編集して、Amazon APIとTwitter APIの認証情報を設定してください。

## 設定方法

### 環境変数の設定

`.env`ファイルに以下の環境変数を設定します：

```
# Amazon Product Advertising API
AMAZON_ACCESS_KEY=your_amazon_access_key
AMAZON_SECRET_KEY=your_amazon_secret_key
AMAZON_PARTNER_TAG=your_amazon_partner_tag
AMAZON_COUNTRY=JP

# X (Twitter) API
TWITTER_API_KEY=your_twitter_api_key
TWITTER_API_SECRET=your_twitter_api_secret
TWITTER_ACCESS_TOKEN=your_twitter_access_token
TWITTER_ACCESS_TOKEN_SECRET=your_twitter_access_token_secret

# Database
DATABASE_PATH=./amazon_bot.db

# Bot Settings
CHECK_INTERVAL_MINUTES=60
DISCOUNT_THRESHOLD=20
MAX_PRICE_JPY=50000
```

### 設定ファイル

`config.json`ファイルでカテゴリ別の監視設定やツイート設定を行います：

```json
{
    "categories": [
        {
            "name": "ゲーム",
            "keywords": ["Nintendo Switch", "PlayStation 5", "Xbox", "ゲームソフト"],
            "min_discount": 15,
            "max_price": 20000
        },
        ...
    ],
    "popular_products": [
        "B08L5TNJHG",  // Nintendo Switch
        "B09DFHJTF5",  // PlayStation 5
        ...
    ],
    "check_schedule": {
        "interval_minutes": 60,
        "daily_summary_time": "21:00",
        "maintenance_day": "monday",
        "maintenance_time": "03:00"
    },
    "tweet_settings": {
        "max_tweets_per_day": 20,
        "min_time_between_tweets_minutes": 30,
        "include_images": true,
        "include_hashtags": true
    }
}
```

## 使用方法

### コマンドラインオプション

```
python main.py [command] [options]
```

利用可能なコマンド：

- `run`: BOTを起動し、スケジュールに従って実行
- `check`: 1回だけ価格チェックを実行
- `add-url`: URLから商品を監視対象に追加
- `add-search`: キーワード検索で商品を監視対象に追加
- `verify`: 認証情報を確認
- `summary`: 日次サマリーを投稿

オプション：

- `--url`: 追加するAmazon商品URL
- `--keywords`: 検索キーワード
- `--category`: 検索カテゴリ
- `--max-results`: 検索結果の最大数

### 使用例

1. BOTを起動
   ```
   python main.py run
   ```

2. 商品URLを監視対象に追加
   ```
   python main.py add-url --url "https://www.amazon.co.jp/dp/B08L5TNJHG"
   ```

3. キーワード検索で商品を追加
   ```
   python main.py add-search --keywords "Nintendo Switch" --max-results 5
   ```

4. 1回だけ価格チェックを実行
   ```
   python main.py check
   ```

## デプロイ方法

開発環境または本番環境にデプロイするには、デプロイスクリプトを使用します：

```
./deploy.sh [環境]
```

環境は `dev` (開発環境) または `prod` (本番環境) を指定します。

本番環境にデプロイすると、systemdサービスとして自動的に起動するように設定されます。

## トラブルシューティング

### よくある問題と解決方法

1. **API認証エラー**
   - `.env`ファイルの認証情報が正しく設定されているか確認してください
   - APIキーの有効期限が切れていないか確認してください

2. **ツイート投稿エラー**
   - X（Twitter）APIの利用制限に達していないか確認してください
   - アカウントの状態を確認してください

3. **商品情報取得エラー**
   - Amazon Product Advertising APIの利用制限に達していないか確認してください
   - ASINが正しいか確認してください

### ログの確認

ログファイルは以下の場所に保存されます：

- `amazon_sale_bot.log`: メインアプリケーションのログ
- `amazon_sale_bot_scheduler.log`: スケジューラーのログ
- `amazon_sale_bot_main.log`: コマンドラインインターフェースのログ

## ライセンス

このプロジェクトはMITライセンスの下で公開されています。詳細は`LICENSE`ファイルを参照してください。

## 免責事項

このBOTを使用する際は、Amazon Product Advertising APIとX（Twitter）APIの利用規約を遵守してください。APIの過度な使用や規約違反によるアカウント停止などの責任は負いかねます。

