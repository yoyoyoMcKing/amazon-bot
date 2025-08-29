import os
import time
import logging
import schedule
from datetime import datetime
from dotenv import load_dotenv

from sale_bot import AmazonSaleBot

# ロギング設定
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("amazon_sale_bot_scheduler.log"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger("Scheduler")

load_dotenv()

class SaleScheduler:
    def __init__(self):
        self.bot = AmazonSaleBot()
        self.check_interval = int(os.getenv('CHECK_INTERVAL_MINUTES', 60))
        
        logger.info("スケジューラー初期化完了")
    
    def setup_schedule(self):
        """スケジュールを設定"""
        # 認証情報を確認
        if not self.bot.verify_credentials():
            logger.error("認証情報の確認に失敗しました。スケジュール設定を中止します。")
            return False
        
        # 定期的な価格チェックとツイート
        schedule.every(self.check_interval).minutes.do(self.run_check_cycle)
        
        # 日次サマリー（毎日21:00）
        schedule.every().day.at("21:00").do(self.run_daily_summary)
        
        # 週次メンテナンス（毎週月曜日の3:00）
        schedule.every().monday.at("03:00").do(self.run_maintenance)
        
        logger.info(f"スケジュール設定完了: チェック間隔={self.check_interval}分")
        return True
    
    def run_check_cycle(self):
        """価格チェックサイクルを実行"""
        logger.info("スケジュールされた価格チェック開始")
        try:
            posted_count = self.bot.run_check_cycle()
            logger.info(f"価格チェック完了: {posted_count}件のツイート")
            return True
        except Exception as e:
            logger.error(f"スケジュールされた価格チェックエラー: {e}")
            return False
    
    def run_daily_summary(self):
        """日次サマリーを実行"""
        logger.info("日次サマリー開始")
        try:
            success = self.bot.post_daily_summary()
            logger.info(f"日次サマリー完了: 成功={success}")
            return success
        except Exception as e:
            logger.error(f"日次サマリーエラー: {e}")
            return False
    
    def run_maintenance(self):
        """週次メンテナンスを実行"""
        logger.info("週次メンテナンス開始")
        try:
            # 一時ファイルのクリーンアップ
            self.bot.cleanup()
            
            # その他のメンテナンス処理
            # - 古いログファイルの削除
            # - データベースの最適化
            # - エラーチェック
            
            logger.info("週次メンテナンス完了")
            return True
        except Exception as e:
            logger.error(f"週次メンテナンスエラー: {e}")
            return False
    
    def run(self):
        """スケジューラーを実行"""
        if not self.setup_schedule():
            return False
        
        logger.info("スケジューラー開始")
        
        try:
            # 起動時に一度実行
            self.run_check_cycle()
            
            # スケジュールに従って実行
            while True:
                schedule.run_pending()
                time.sleep(1)
                
        except KeyboardInterrupt:
            logger.info("スケジューラー停止（キーボード割り込み）")
        except Exception as e:
            logger.error(f"スケジューラーエラー: {e}")
        
        return True

if __name__ == "__main__":
    scheduler = SaleScheduler()
    scheduler.run()

