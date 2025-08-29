# Amazon セール・特価アラート BOT 運用ガイド

## 目次

1. [はじめに](#はじめに)
2. [初期設定](#初期設定)
   - [APIキーの取得](#apiキーの取得)
   - [環境変数の設定](#環境変数の設定)
   - [設定ファイルのカスタマイズ](#設定ファイルのカスタマイズ)
3. [日常的な運用](#日常的な運用)
   - [監視商品の追加](#監視商品の追加)
   - [ツイート内容のカスタマイズ](#ツイート内容のカスタマイズ)
   - [スケジュール設定](#スケジュール設定)
4. [パフォーマンス最適化](#パフォーマンス最適化)
   - [効果的な商品選定](#効果的な商品選定)
   - [最適なツイート頻度](#最適なツイート頻度)
   - [アフィリエイト収益の最大化](#アフィリエイト収益の最大化)
5. [メンテナンス](#メンテナンス)
   - [ログの確認と管理](#ログの確認と管理)
   - [データベースのバックアップ](#データベースのバックアップ)
   - [システムアップデート](#システムアップデート)
6. [トラブルシューティング](#トラブルシューティング)
   - [一般的な問題と解決策](#一般的な問題と解決策)
   - [エラーコードの説明](#エラーコードの説明)
7. [よくある質問](#よくある質問)

## はじめに

このガイドでは、Amazon セール・特価アラート BOT の運用方法について詳しく説明します。このBOTは、Amazon商品の価格を監視し、セールや特価情報をX（Twitter）に自動投稿することで、アフィリエイト収益を獲得するためのツールです。

効果的な運用のためには、以下の点に注意してください：

- 定期的な監視商品のメンテナンス
- ツイート内容の最適化
- API利用制限の管理
- パフォーマンスの定期的な分析

## 初期設定

### APIキーの取得

#### Amazon Product Advertising API

1. [Amazonアソシエイトプログラム](https://affiliate.amazon.co.jp/)に登録
2. アソシエイトIDを取得
3. [Product Advertising API](https://affiliate-program.amazon.com/gp/advertising/api/detail/main.html)にアクセス
4. 「Join」をクリックして申請
5. 承認後、アクセスキーとシークレットキーを取得

#### X（Twitter）API

1. [X Developer Platform](https://developer.x.com/)にアクセス
2. 開発者アカウントを作成
3. プロジェクトとアプリを作成
4. APIキー、APIシークレット、アクセストークン、アクセストークンシークレットを取得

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

### 設定ファイルのカスタマイズ

`config.json`ファイルで以下の設定をカスタマイズできます：

#### カテゴリ設定

```json
"categories": [
    {
        "name": "ゲーム",
        "keywords": ["Nintendo Switch", "PlayStation 5", "Xbox", "ゲームソフト"],
        "min_discount": 15,
        "max_price": 20000
    }
]
```

- `name`: カテゴリ名
- `keywords`: 検索キーワード
- `min_discount`: 最小割引率（%）
- `max_price`: 最大価格（円）

#### 人気商品設定

```json
"popular_products": [
    "B08L5TNJHG",  // Nintendo Switch
    "B09DFHJTF5"   // PlayStation 5
]
```

ASINを指定して、特定の人気商品を監視対象に追加できます。

#### スケジュール設定

```json
"check_schedule": {
    "interval_minutes": 60,
    "daily_summary_time": "21:00",
    "maintenance_day": "monday",
    "maintenance_time": "03:00"
}
```

- `interval_minutes`: 価格チェックの間隔（分）
- `daily_summary_time`: 日次サマリーの投稿時間
- `maintenance_day`: メンテナンス実行曜日
- `maintenance_time`: メンテナンス実行時間

#### ツイート設定

```json
"tweet_settings": {
    "max_tweets_per_day": 20,
    "min_time_between_tweets_minutes": 30,
    "include_images": true,
    "include_hashtags": true
}
```

- `max_tweets_per_day`: 1日の最大ツイート数
- `min_time_between_tweets_minutes`: ツイート間の最小間隔（分）
- `include_images`: 画像を含めるかどうか
- `include_hashtags`: ハッシュタグを含めるかどうか

## 日常的な運用

### 監視商品の追加

#### URLから追加

特定の商品を監視対象に追加するには：

```
python main.py add-url --url "https://www.amazon.co.jp/dp/B08L5TNJHG"
```

#### キーワード検索から追加

キーワードで検索して複数の商品を追加するには：

```
python main.py add-search --keywords "Nintendo Switch" --max-results 5
```

カテゴリを指定することもできます：

```
python main.py add-search --keywords "ヘッドホン" --category "Electronics" --max-results 10
```

### ツイート内容のカスタマイズ

ツイート内容をカスタマイズするには、`tweet_generator.py`ファイルを編集します。以下の要素をカスタマイズできます：

- `sale_emojis`: セール関連の絵文字
- `category_emojis`: カテゴリ別の絵文字
- `sale_phrases`: セール関連のフレーズ
- `urgency_phrases`: 緊急性を表すフレーズ
- `hashtags`: ハッシュタグ

例えば、セール関連のフレーズを追加するには：

```python
self.sale_phrases = [
    "激安セール中",
    "特価情報",
    "限定セール",
    "大幅値下げ",
    "お買い得",
    "セール価格",
    "特別価格",
    "今だけ特価",
    "緊急値下げ",
    "破格の安さ",
    "超特価", # 追加
    "爆安セール" # 追加
]
```

### スケジュール設定

スケジュールを変更するには、`scheduler.py`ファイルを編集します。

例えば、チェック間隔を30分に変更するには：

```python
schedule.every(30).minutes.do(self.run_check_cycle)
```

日次サマリーの時間を変更するには：

```python
schedule.every().day.at("18:00").do(self.run_daily_summary)
```

## パフォーマンス最適化

### 効果的な商品選定

効果的な商品選定のためのヒント：

1. **人気カテゴリを選ぶ**
   - ゲーム機、スマートフォン、家電などの人気カテゴリ
   - 季節商品（夏はクーラー、冬は暖房器具など）

2. **価格帯を考慮する**
   - 1,000円〜50,000円の商品が最も反応が良い
   - 高額商品は割引率が高い場合に効果的

3. **レビュー数を確認する**
   - レビュー数が多い商品は信頼性が高い
   - 星評価が4以上の商品を優先する

### 最適なツイート頻度

最適なツイート頻度は以下の要素によって異なります：

- フォロワー数
- フォロワーの活動時間帯
- 競合アカウントの投稿頻度

一般的には、以下の頻度が推奨されます：

- 小規模アカウント（〜1,000フォロワー）: 1日5〜10ツイート
- 中規模アカウント（1,000〜10,000フォロワー）: 1日10〜15ツイート
- 大規模アカウント（10,000フォロワー〜）: 1日15〜20ツイート

### アフィリエイト収益の最大化

アフィリエイト収益を最大化するためのヒント：

1. **高単価商品を優先する**
   - 報酬率が高いカテゴリを選ぶ（家電、パソコン、カメラなど）
   - 季節商品やイベント商品を狙う

2. **割引率を強調する**
   - 30%以上の割引は特に反応が良い
   - 「タイムセール」「限定価格」などの言葉を使う

3. **投稿タイミングを最適化する**
   - 平日: 朝7〜9時、昼12〜13時、夜19〜23時
   - 週末: 朝9〜11時、夜19〜24時

## メンテナンス

### ログの確認と管理

ログファイルは以下の場所に保存されます：

- `amazon_sale_bot.log`: メインアプリケーションのログ
- `amazon_sale_bot_scheduler.log`: スケジューラーのログ
- `amazon_sale_bot_main.log`: コマンドラインインターフェースのログ

定期的にログを確認し、エラーや警告がないか確認してください。

ログファイルが大きくなりすぎないように、定期的にローテーションすることをお勧めします：

```bash
# ログファイルのローテーション
mv amazon_sale_bot.log amazon_sale_bot.log.old
gzip amazon_sale_bot.log.old
```

### データベースのバックアップ

データベースは定期的にバックアップすることをお勧めします：

```bash
# データベースのバックアップ
cp amazon_bot.db amazon_bot.db.backup
```

自動バックアップスクリプトを作成することもできます：

```bash
#!/bin/bash
# backup.sh
DATE=$(date +%Y%m%d)
cp amazon_bot.db backups/amazon_bot.db.$DATE
find backups/ -name "amazon_bot.db.*" -mtime +30 -delete
```

### システムアップデート

システムを最新の状態に保つために、定期的に依存パッケージをアップデートしてください：

```bash
pip install -r requirements.txt --upgrade
```

## トラブルシューティング

### 一般的な問題と解決策

#### API認証エラー

**問題**: `認証エラー: Invalid signature/timestamp/keys`

**解決策**:
1. `.env`ファイルの認証情報が正しいか確認
2. サーバーの時刻が正確か確認
3. APIキーの有効期限が切れていないか確認

#### ツイート投稿エラー

**問題**: `ツイート投稿エラー: Rate limit exceeded`

**解決策**:
1. ツイート頻度を下げる
2. `min_time_between_tweets_minutes`の値を増やす
3. X（Twitter）APIの利用制限を確認

#### 商品情報取得エラー

**問題**: `商品情報取得エラー: ItemNotFound`

**解決策**:
1. ASINが正しいか確認
2. 商品が販売中か確認
3. Amazon Product Advertising APIの利用制限を確認

### エラーコードの説明

| エラーコード | 説明 | 解決策 |
|------------|------|--------|
| E001 | API認証エラー | 認証情報を確認 |
| E002 | レート制限エラー | 頻度を下げる |
| E003 | 商品情報取得エラー | ASINを確認 |
| E004 | データベースエラー | DBファイルの権限を確認 |
| E005 | 画像処理エラー | 一時ディレクトリの権限を確認 |

## よくある質問

### Q: どのくらいの頻度でツイートするのが最適ですか？

A: フォロワー数や商品カテゴリによって異なりますが、一般的には1日5〜20ツイートが推奨されます。ただし、フォロワーの反応を見ながら調整することが重要です。

### Q: どのような商品が最も収益が高いですか？

A: 一般的に、家電、パソコン、カメラなどの高単価商品が収益が高い傾向にあります。また、季節商品（夏はクーラー、冬は暖房器具など）も時期によって高い収益が期待できます。

### Q: APIの利用制限はありますか？

A: はい、Amazon Product Advertising APIとX（Twitter）APIには利用制限があります。Amazon APIは1日あたりのリクエスト数に制限があり、X APIはツイート頻度や操作回数に制限があります。詳細は各APIのドキュメントを参照してください。

### Q: ツイートの内容をカスタマイズできますか？

A: はい、`tweet_generator.py`ファイルを編集することで、ツイートの内容をカスタマイズできます。セールフレーズ、絵文字、ハッシュタグなどを変更できます。

### Q: 複数のTwitterアカウントで運用できますか？

A: はい、複数のTwitterアカウントで運用する場合は、アカウントごとに別々の`.env`ファイルを用意し、切り替えて使用することができます。例えば、`.env.account1`と`.env.account2`を作成し、使用するアカウントに応じてコピーして使用します。

