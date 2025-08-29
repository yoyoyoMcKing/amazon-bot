import os
import time
import logging
from typing import Dict, List, Optional
from datetime import datetime
from dotenv import load_dotenv

from database import DatabaseManager
from amazon_api import AmazonProductAPI
from price_monitor import PriceMonitor
from twitter_api import TwitterAPI
from tweet_generator import TweetGenerator
from image_processor import ImageProcessor

# ロギング設定
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("amazon_sale_bot.log"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger("AmazonSaleBot")

load_dotenv()

class AmazonSaleBot:
    def __init__(self):
        self.db = DatabaseManager()
        self.amazon_api = AmazonProductAPI()
        self.price_monitor = PriceMonitor()
        self.twitter_api = TwitterAPI()
        self.tweet_generator = TweetGenerator()
        self.image_processor = ImageProcessor()
        
        self.check_interval = int(os.getenv('CHECK_INTERVAL_MINUTES', 60))
        self.discount_threshold = float(os.getenv('DISCOUNT_THRESHOLD', 20))
        self.max_price = int(os.getenv('MAX_PRICE_JPY', 50000))
        
        # 一時ディレクトリを作成
        os.makedirs("./temp", exist_ok=True)
        
        logger.info("AmazonSaleBot初期化完了")
    
    def run_check_cycle(self) -> int:
        """価格チェックサイクルを実行"""
        logger.info("価格チェックサイクル開始")
        
        try:
            # 全商品の価格をチェック
            sale_alerts = self.price_monitor.check_all_products()
            
            if not sale_alerts:
                logger.info("セール対象商品はありませんでした")
                return 0
            
            logger.info(f"{len(sale_alerts)}件のセール対象商品を検出")
            
            # セール商品をツイート
            posted_count = 0
            for alert in sale_alerts:
                success = self.post_sale_alert(alert)
                if success:
                    posted_count += 1
                
                # API制限を考慮して少し待機
                time.sleep(5)
            
            logger.info(f"{posted_count}件のセール情報をツイートしました")
            return posted_count
            
        except Exception as e:
            logger.error(f"チェックサイクルエラー: {e}")
            return 0
    
    def post_sale_alert(self, alert_data: Dict) -> bool:
        """セールアラートをツイート"""
        try:
            asin = alert_data['asin']
            product_info = alert_data['product_info']
            
            logger.info(f"セール商品ツイート準備: {product_info['title']} ({asin})")
            
            # 画像を準備
            image_path = self.image_processor.create_sale_image(alert_data)
            
            # ツイート内容を生成
            tweet_text = self.tweet_generator.generate_sale_tweet(alert_data)
            
            # ツイートを投稿
            tweet_result = self.twitter_api.post_tweet(tweet_text, image_path)
            
            if tweet_result:
                # ツイート履歴を記録
                self.db.add_tweet_record(
                    asin=asin,
                    tweet_id=tweet_result['tweet_id'],
                    tweet_text=tweet_result['text'],
                    price=alert_data['current_price'],
                    discount_percentage=alert_data.get('discount_percentage')
                )
                
                logger.info(f"ツイート成功: {asin}")
                return True
            else:
                logger.error(f"ツイート失敗: {asin}")
                return False
                
        except Exception as e:
            logger.error(f"セールアラートツイートエラー: {e}")
            return False
    
    def add_product_by_url(self, amazon_url: str) -> bool:
        """Amazon URLから商品を監視対象に追加"""
        try:
            asin = self.amazon_api.extract_asin_from_url(amazon_url)
            if not asin:
                logger.error(f"URLからASINを抽出できませんでした: {amazon_url}")
                return False
            
            return self.price_monitor.add_product_to_watch(asin)
            
        except Exception as e:
            logger.error(f"URL商品追加エラー: {e}")
            return False
    
    def add_products_by_search(self, keywords: str, category: str = None, 
                             max_results: int = 10) -> int:
        """キーワード検索で商品を監視対象に追加"""
        try:
            return self.price_monitor.search_and_add_products(keywords, category, max_results)
        except Exception as e:
            logger.error(f"検索商品追加エラー: {e}")
            return 0
    
    def post_daily_summary(self) -> bool:
        """日次サマリーをツイート"""
        try:
            # 今日ツイートした商品数を取得
            # 実際の実装では、日付範囲でツイート履歴を取得する処理が必要
            
            # 仮のデータ
            sale_count = 10
            best_deals = []
            
            # サマリーツイートを生成
            tweet_text = self.tweet_generator.generate_daily_summary_tweet(sale_count, best_deals)
            
            # ツイートを投稿
            tweet_result = self.twitter_api.post_tweet(tweet_text)
            
            if tweet_result:
                logger.info("日次サマリーツイート成功")
                return True
            else:
                logger.error("日次サマリーツイート失敗")
                return False
                
        except Exception as e:
            logger.error(f"日次サマリーツイートエラー: {e}")
            return False
    
    def cleanup(self):
        """クリーンアップ処理"""
        try:
            self.image_processor.cleanup_temp_files()
            logger.info("クリーンアップ完了")
        except Exception as e:
            logger.error(f"クリーンアップエラー: {e}")
    
    def verify_credentials(self) -> bool:
        """認証情報を確認"""
        try:
            # Twitter認証確認
            twitter_ok = self.twitter_api.verify_credentials()
            
            # Amazon API確認（テスト商品情報取得）
            test_asin = "B08L5TNJHG"  # Nintendo Switch
            amazon_ok = self.amazon_api.get_product_info(test_asin) is not None
            
            if twitter_ok and amazon_ok:
                logger.info("認証情報確認OK")
                return True
            else:
                logger.error(f"認証情報確認NG: Twitter={twitter_ok}, Amazon={amazon_ok}")
                return False
                
        except Exception as e:
            logger.error(f"認証情報確認エラー: {e}")
            return False

