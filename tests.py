#!/usr/bin/env python3
import os
import sys
import unittest
import json
from unittest.mock import patch, MagicMock

# テスト対象のモジュールをインポート
from database import DatabaseManager
from amazon_api import AmazonProductAPI
from price_monitor import PriceMonitor
from twitter_api import TwitterAPI
from tweet_generator import TweetGenerator
from image_processor import ImageProcessor
from sale_bot import AmazonSaleBot

class TestDatabaseManager(unittest.TestCase):
    """データベース管理クラスのテスト"""
    
    def setUp(self):
        # テスト用のデータベースパス
        self.test_db_path = "./test_amazon_bot.db"
        self.db = DatabaseManager(self.test_db_path)
    
    def tearDown(self):
        # テスト用データベースを削除
        if os.path.exists(self.test_db_path):
            os.remove(self.test_db_path)
    
    def test_add_product(self):
        """商品追加のテスト"""
        result = self.db.add_product(
            asin="B08L5TNJHG",
            title="Nintendo Switch",
            brand="Nintendo",
            category="ゲーム機本体",
            image_url="https://example.com/image.jpg",
            product_url="https://example.com/product"
        )
        self.assertTrue(result)
    
    def test_add_price_record(self):
        """価格履歴追加のテスト"""
        # 商品を追加
        self.db.add_product(
            asin="B08L5TNJHG",
            title="Nintendo Switch",
            brand="Nintendo"
        )
        
        # 価格履歴を追加
        result = self.db.add_price_record(
            asin="B08L5TNJHG",
            price=32800,
            original_price=37800,
            discount_percentage=13.2
        )
        self.assertTrue(result)
    
    def test_get_latest_price(self):
        """最新価格取得のテスト"""
        # 商品を追加
        self.db.add_product(
            asin="B08L5TNJHG",
            title="Nintendo Switch"
        )
        
        # 価格履歴を追加
        self.db.add_price_record(
            asin="B08L5TNJHG",
            price=32800,
            original_price=37800,
            discount_percentage=13.2
        )
        
        # 最新価格を取得
        price_info = self.db.get_latest_price("B08L5TNJHG")
        self.assertIsNotNone(price_info)
        self.assertEqual(price_info['price'], 32800)
        self.assertEqual(price_info['original_price'], 37800)
        self.assertAlmostEqual(price_info['discount_percentage'], 13.2)

class TestAmazonAPI(unittest.TestCase):
    """Amazon API連携クラスのテスト"""
    
    @patch('amazon_paapi.AmazonApi')
    def setUp(self, mock_amazon_api):
        # モックの設定
        self.mock_amazon_api = mock_amazon_api
        
        # 環境変数をモック
        self.env_patcher = patch.dict('os.environ', {
            'AMAZON_ACCESS_KEY': 'test_key',
            'AMAZON_SECRET_KEY': 'test_secret',
            'AMAZON_PARTNER_TAG': 'test_tag',
            'AMAZON_COUNTRY': 'JP'
        })
        self.env_patcher.start()
        
        # テスト対象のインスタンス
        self.amazon_api = AmazonProductAPI()
    
    def tearDown(self):
        self.env_patcher.stop()
    
    def test_extract_asin_from_url(self):
        """URLからASIN抽出のテスト"""
        # 通常のURL
        url1 = "https://www.amazon.co.jp/dp/B08L5TNJHG"
        self.assertEqual(self.amazon_api.extract_asin_from_url(url1), "B08L5TNJHG")
        
        # 商品ページURL
        url2 = "https://www.amazon.co.jp/Nintendo-Switch-Joy-Con-%E3%83%8D%E3%82%AA%E3%83%B3%E3%83%96%E3%83%AB%E3%83%BC-%E3%83%8D%E3%82%AA%E3%83%B3%E3%83%AC%E3%83%83%E3%83%89/dp/B08L5TNJHG"
        self.assertEqual(self.amazon_api.extract_asin_from_url(url2), "B08L5TNJHG")
        
        # gp/product形式
        url3 = "https://www.amazon.co.jp/gp/product/B08L5TNJHG"
        self.assertEqual(self.amazon_api.extract_asin_from_url(url3), "B08L5TNJHG")
    
    def test_generate_affiliate_url(self):
        """アフィリエイトURL生成のテスト"""
        asin = "B08L5TNJHG"
        expected_url = f"https://www.amazon.co.jp/dp/{asin}?tag=test_tag"
        self.assertEqual(self.amazon_api.generate_affiliate_url(asin), expected_url)

class TestTweetGenerator(unittest.TestCase):
    """ツイート生成クラスのテスト"""
    
    def setUp(self):
        self.tweet_generator = TweetGenerator()
    
    def test_generate_sale_tweet(self):
        """セールツイート生成のテスト"""
        # テスト用のデータ
        alert_data = {
            'asin': 'B08L5TNJHG',
            'product_info': {
                'title': 'Nintendo Switch Joy-Con (L) ネオンブルー/ (R) ネオンレッド',
                'brand': 'Nintendo',
                'category': 'ゲーム機本体',
                'image_url': 'https://example.com/image.jpg',
                'product_url': 'https://example.com/product'
            },
            'current_price': 3280000,  # 32,800円（100倍で保存）
            'original_price': 3780000,  # 37,800円
            'discount_percentage': 13.2,
            'affiliate_url': 'https://www.amazon.co.jp/dp/B08L5TNJHG?tag=test_tag',
            'image_url': 'https://example.com/image.jpg',
            'rating': 4.5,
            'review_count': 1000
        }
        
        # ツイート生成
        tweet = self.tweet_generator.generate_sale_tweet(alert_data)
        
        # 検証
        self.assertIsNotNone(tweet)
        self.assertIn('Nintendo Switch', tweet)
        self.assertIn('32,800円', tweet)
        self.assertIn('13%OFF', tweet)
        self.assertIn('https://www.amazon.co.jp/dp/B08L5TNJHG?tag=test_tag', tweet)
    
    def test_shorten_title(self):
        """タイトル短縮のテスト"""
        long_title = "これは非常に長いタイトルです。50文字を超えるタイトルは短縮されるべきです。このテストでは短縮機能が正しく動作することを確認します。"
        shortened = self.tweet_generator._shorten_title(long_title, 50)
        
        self.assertLessEqual(len(shortened), 53)  # 50文字 + "..."
        self.assertTrue(shortened.endswith("..."))

class TestImageProcessor(unittest.TestCase):
    """画像処理クラスのテスト"""
    
    def setUp(self):
        self.test_temp_dir = "./test_temp"
        os.makedirs(self.test_temp_dir, exist_ok=True)
        self.image_processor = ImageProcessor(self.test_temp_dir)
    
    def tearDown(self):
        # テスト用ディレクトリを削除
        self.image_processor.cleanup_temp_files()
        if os.path.exists(self.test_temp_dir):
            os.rmdir(self.test_temp_dir)

class TestSaleBot(unittest.TestCase):
    """セールボットクラスのテスト"""
    
    @patch('sale_bot.AmazonProductAPI')
    @patch('sale_bot.TwitterAPI')
    @patch('sale_bot.PriceMonitor')
    @patch('sale_bot.TweetGenerator')
    @patch('sale_bot.ImageProcessor')
    @patch('sale_bot.DatabaseManager')
    def setUp(self, mock_db, mock_img, mock_tweet_gen, mock_price, mock_twitter, mock_amazon):
        # モックの設定
        self.mock_db = mock_db.return_value
        self.mock_img = mock_img.return_value
        self.mock_tweet_gen = mock_tweet_gen.return_value
        self.mock_price = mock_price.return_value
        self.mock_twitter = mock_twitter.return_value
        self.mock_amazon = mock_amazon.return_value
        
        # 環境変数をモック
        self.env_patcher = patch.dict('os.environ', {
            'CHECK_INTERVAL_MINUTES': '60',
            'DISCOUNT_THRESHOLD': '20',
            'MAX_PRICE_JPY': '50000'
        })
        self.env_patcher.start()
        
        # テスト対象のインスタンス
        self.sale_bot = AmazonSaleBot()
    
    def tearDown(self):
        self.env_patcher.stop()
    
    def test_post_sale_alert(self):
        """セールアラート投稿のテスト"""
        # モックの設定
        self.mock_img.create_sale_image.return_value = "/path/to/image.jpg"
        self.mock_tweet_gen.generate_sale_tweet.return_value = "テストツイート"
        self.mock_twitter.post_tweet.return_value = {
            'tweet_id': '123456789',
            'text': 'テストツイート',
            'success': True
        }
        
        # テスト用のデータ
        alert_data = {
            'asin': 'B08L5TNJHG',
            'product_info': {
                'title': 'Nintendo Switch',
                'brand': 'Nintendo',
                'category': 'ゲーム機本体',
                'image_url': 'https://example.com/image.jpg',
                'product_url': 'https://example.com/product'
            },
            'current_price': 3280000,
            'original_price': 3780000,
            'discount_percentage': 13.2,
            'affiliate_url': 'https://www.amazon.co.jp/dp/B08L5TNJHG?tag=test_tag',
            'image_url': 'https://example.com/image.jpg'
        }
        
        # テスト実行
        result = self.sale_bot.post_sale_alert(alert_data)
        
        # 検証
        self.assertTrue(result)
        self.mock_img.create_sale_image.assert_called_once_with(alert_data)
        self.mock_tweet_gen.generate_sale_tweet.assert_called_once_with(alert_data)
        self.mock_twitter.post_tweet.assert_called_once_with("テストツイート", "/path/to/image.jpg")
        self.mock_db.add_tweet_record.assert_called_once()

def run_tests():
    """テストを実行"""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # テストケースを追加
    suite.addTests(loader.loadTestsFromTestCase(TestDatabaseManager))
    suite.addTests(loader.loadTestsFromTestCase(TestAmazonAPI))
    suite.addTests(loader.loadTestsFromTestCase(TestTweetGenerator))
    suite.addTests(loader.loadTestsFromTestCase(TestImageProcessor))
    suite.addTests(loader.loadTestsFromTestCase(TestSaleBot))
    
    # テスト実行
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result.wasSuccessful()

if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)

