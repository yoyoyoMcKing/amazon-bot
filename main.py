#!/usr/bin/env python3
import os
import sys
import argparse
import logging
from dotenv import load_dotenv

from sale_bot import AmazonSaleBot
from scheduler import SaleScheduler

# ロギング設定
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("amazon_sale_bot_main.log"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger("Main")

load_dotenv()

def main():
    """メイン関数"""
    parser = argparse.ArgumentParser(description='Amazon Sale Bot')
    
    # コマンドの追加
    parser.add_argument('command', choices=[
        'run', 'check', 'add-url', 'add-search', 'verify', 'summary'
    ], help='実行するコマンド')
    
    # オプションの追加
    parser.add_argument('--url', help='追加するAmazon商品URL')
    parser.add_argument('--keywords', help='検索キーワード')
    parser.add_argument('--category', help='検索カテゴリ')
    parser.add_argument('--max-results', type=int, default=10, help='検索結果の最大数')
    
    args = parser.parse_args()
    
    # 環境変数の確認
    required_env_vars = [
        'AMAZON_ACCESS_KEY', 'AMAZON_SECRET_KEY', 'AMAZON_PARTNER_TAG',
        'TWITTER_API_KEY', 'TWITTER_API_SECRET', 
        'TWITTER_ACCESS_TOKEN', 'TWITTER_ACCESS_TOKEN_SECRET'
    ]
    
    missing_vars = [var for var in required_env_vars if not os.getenv(var)]
    if missing_vars:
        logger.error(f"必要な環境変数が設定されていません: {', '.join(missing_vars)}")
        logger.error("'.env'ファイルを確認してください")
        return 1
    
    try:
        bot = AmazonSaleBot()
        
        if args.command == 'run':
            # スケジューラーを起動
            scheduler = SaleScheduler()
            scheduler.run()
            
        elif args.command == 'check':
            # 1回だけチェックを実行
            posted_count = bot.run_check_cycle()
            logger.info(f"チェック完了: {posted_count}件のツイート")
            
        elif args.command == 'add-url':
            # URLから商品を追加
            if not args.url:
                logger.error("--url オプションが必要です")
                return 1
                
            success = bot.add_product_by_url(args.url)
            if success:
                logger.info(f"商品を追加しました: {args.url}")
            else:
                logger.error(f"商品の追加に失敗しました: {args.url}")
                
        elif args.command == 'add-search':
            # 検索から商品を追加
            if not args.keywords:
                logger.error("--keywords オプションが必要です")
                return 1
                
            added_count = bot.add_products_by_search(
                args.keywords, 
                args.category, 
                args.max_results
            )
            
            logger.info(f"{added_count}件の商品を追加しました")
            
        elif args.command == 'verify':
            # 認証情報を確認
            success = bot.verify_credentials()
            if success:
                logger.info("認証情報の確認に成功しました")
            else:
                logger.error("認証情報の確認に失敗しました")
                return 1
                
        elif args.command == 'summary':
            # 日次サマリーを投稿
            success = bot.post_daily_summary()
            if success:
                logger.info("日次サマリーの投稿に成功しました")
            else:
                logger.error("日次サマリーの投稿に失敗しました")
                return 1
    
    except Exception as e:
        logger.error(f"エラーが発生しました: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())

