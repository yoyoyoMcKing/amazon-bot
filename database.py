import sqlite3
import os
from datetime import datetime
from typing import List, Dict, Optional

class DatabaseManager:
    def __init__(self, db_path: str = "./amazon_bot.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """データベースとテーブルを初期化"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # 商品テーブル
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS products (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    asin TEXT UNIQUE NOT NULL,
                    title TEXT NOT NULL,
                    brand TEXT,
                    category TEXT,
                    image_url TEXT,
                    product_url TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 価格履歴テーブル
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS price_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    asin TEXT NOT NULL,
                    price INTEGER NOT NULL,
                    original_price INTEGER,
                    discount_percentage REAL,
                    currency TEXT DEFAULT 'JPY',
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (asin) REFERENCES products (asin)
                )
            ''')
            
            # ツイート履歴テーブル
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS tweet_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    asin TEXT NOT NULL,
                    tweet_id TEXT,
                    tweet_text TEXT NOT NULL,
                    price INTEGER NOT NULL,
                    discount_percentage REAL,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (asin) REFERENCES products (asin)
                )
            ''')
            
            # 監視対象商品テーブル
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS watched_products (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    asin TEXT UNIQUE NOT NULL,
                    keywords TEXT,
                    min_discount_percentage REAL DEFAULT 20.0,
                    max_price INTEGER DEFAULT 50000,
                    is_active BOOLEAN DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (asin) REFERENCES products (asin)
                )
            ''')
            
            conn.commit()
    
    def add_product(self, asin: str, title: str, brand: str = None, 
                   category: str = None, image_url: str = None, 
                   product_url: str = None) -> bool:
        """商品を追加"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT OR REPLACE INTO products 
                    (asin, title, brand, category, image_url, product_url, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (asin, title, brand, category, image_url, product_url, datetime.now()))
                conn.commit()
                return True
        except Exception as e:
            print(f"商品追加エラー: {e}")
            return False
    
    def add_price_record(self, asin: str, price: int, original_price: int = None, 
                        discount_percentage: float = None) -> bool:
        """価格履歴を追加"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO price_history 
                    (asin, price, original_price, discount_percentage)
                    VALUES (?, ?, ?, ?)
                ''', (asin, price, original_price, discount_percentage))
                conn.commit()
                return True
        except Exception as e:
            print(f"価格履歴追加エラー: {e}")
            return False
    
    def add_tweet_record(self, asin: str, tweet_id: str, tweet_text: str, 
                        price: int, discount_percentage: float = None) -> bool:
        """ツイート履歴を追加"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO tweet_history 
                    (asin, tweet_id, tweet_text, price, discount_percentage)
                    VALUES (?, ?, ?, ?, ?)
                ''', (asin, tweet_id, tweet_text, price, discount_percentage))
                conn.commit()
                return True
        except Exception as e:
            print(f"ツイート履歴追加エラー: {e}")
            return False
    
    def add_watched_product(self, asin: str, keywords: str = None, 
                           min_discount_percentage: float = 20.0, 
                           max_price: int = 50000) -> bool:
        """監視対象商品を追加"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT OR REPLACE INTO watched_products 
                    (asin, keywords, min_discount_percentage, max_price)
                    VALUES (?, ?, ?, ?)
                ''', (asin, keywords, min_discount_percentage, max_price))
                conn.commit()
                return True
        except Exception as e:
            print(f"監視対象商品追加エラー: {e}")
            return False
    
    def get_latest_price(self, asin: str) -> Optional[Dict]:
        """最新の価格情報を取得"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT price, original_price, discount_percentage, timestamp
                    FROM price_history 
                    WHERE asin = ? 
                    ORDER BY timestamp DESC 
                    LIMIT 1
                ''', (asin,))
                result = cursor.fetchone()
                if result:
                    return {
                        'price': result[0],
                        'original_price': result[1],
                        'discount_percentage': result[2],
                        'timestamp': result[3]
                    }
                return None
        except Exception as e:
            print(f"最新価格取得エラー: {e}")
            return None
    
    def get_watched_products(self) -> List[str]:
        """監視対象商品のASINリストを取得"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT asin FROM watched_products 
                    WHERE is_active = 1
                ''')
                return [row[0] for row in cursor.fetchall()]
        except Exception as e:
            print(f"監視対象商品取得エラー: {e}")
            return []
    
    def get_product_info(self, asin: str) -> Optional[Dict]:
        """商品情報を取得"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT title, brand, category, image_url, product_url
                    FROM products 
                    WHERE asin = ?
                ''', (asin,))
                result = cursor.fetchone()
                if result:
                    return {
                        'asin': asin,
                        'title': result[0],
                        'brand': result[1],
                        'category': result[2],
                        'image_url': result[3],
                        'product_url': result[4]
                    }
                return None
        except Exception as e:
            print(f"商品情報取得エラー: {e}")
            return None
    
    def has_recent_tweet(self, asin: str, hours: int = 24) -> bool:
        """指定時間内にツイートしたかチェック"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT COUNT(*) FROM tweet_history 
                    WHERE asin = ? AND timestamp > datetime('now', '-{} hours')
                '''.format(hours), (asin,))
                count = cursor.fetchone()[0]
                return count > 0
        except Exception as e:
            print(f"最近のツイートチェックエラー: {e}")
            return False

