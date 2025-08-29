import os
import time
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from database import DatabaseManager
from amazon_api import AmazonProductAPI
from dotenv import load_dotenv

load_dotenv()

class PriceMonitor:
    def __init__(self):
        self.db = DatabaseManager()
        self.amazon_api = AmazonProductAPI()
        self.discount_threshold = float(os.getenv('DISCOUNT_THRESHOLD', 20))
        self.max_price = int(os.getenv('MAX_PRICE_JPY', 50000))
    
    def add_product_to_watch(self, asin: str, keywords: str = None, 
                           min_discount: float = None, max_price: int = None) -> bool:
        """商品を監視対象に追加"""
        try:
            # 商品情報を取得
            product_info = self.amazon_api.get_product_info(asin)
            if not product_info:
                print(f"商品情報を取得できませんでした: {asin}")
                return False
            
            # 商品をデータベースに追加
            self.db.add_product(
                asin=asin,
                title=product_info['title'],
                brand=product_info['brand'],
                category=product_info['category'],
                image_url=product_info['image_url'],
                product_url=product_info['product_url']
            )
            
            # 初期価格を記録
            if product_info['price']:
                self.db.add_price_record(
                    asin=asin,
                    price=product_info['price'],
                    original_price=product_info['original_price'],
                    discount_percentage=product_info['discount_percentage']
                )
            
            # 監視対象に追加
            min_discount = min_discount or self.discount_threshold
            max_price = max_price or self.max_price
            
            success = self.db.add_watched_product(
                asin=asin,
                keywords=keywords,
                min_discount_percentage=min_discount,
                max_price=max_price
            )
            
            if success:
                print(f"商品を監視対象に追加しました: {product_info['title']} ({asin})")
            
            return success
            
        except Exception as e:
            print(f"商品監視追加エラー: {e}")
            return False
    
    def check_all_products(self) -> List[Dict]:
        """全ての監視対象商品の価格をチェック"""
        watched_asins = self.db.get_watched_products()
        sale_alerts = []
        
        print(f"監視対象商品数: {len(watched_asins)}")
        
        for asin in watched_asins:
            try:
                alert = self.check_product_price(asin)
                if alert:
                    sale_alerts.append(alert)
                
                # API制限を考慮して少し待機
                time.sleep(1)
                
            except Exception as e:
                print(f"商品価格チェックエラー ({asin}): {e}")
                continue
        
        return sale_alerts
    
    def check_product_price(self, asin: str) -> Optional[Dict]:
        """個別商品の価格をチェック"""
        try:
            # 現在の商品情報を取得
            current_info = self.amazon_api.get_product_info(asin)
            if not current_info or not current_info['price']:
                print(f"商品情報または価格を取得できませんでした: {asin}")
                return None
            
            # 前回の価格を取得
            previous_price = self.db.get_latest_price(asin)
            
            # 新しい価格を記録
            self.db.add_price_record(
                asin=asin,
                price=current_info['price'],
                original_price=current_info['original_price'],
                discount_percentage=current_info['discount_percentage']
            )
            
            # セール判定
            is_sale = self._is_sale_worthy(current_info, previous_price)
            
            if is_sale:
                # 最近ツイートしていないかチェック
                if not self.db.has_recent_tweet(asin, hours=24):
                    product_info = self.db.get_product_info(asin)
                    
                    alert = {
                        'asin': asin,
                        'product_info': product_info,
                        'current_price': current_info['price'],
                        'original_price': current_info['original_price'],
                        'discount_percentage': current_info['discount_percentage'],
                        'price_change': self._calculate_price_change(current_info, previous_price),
                        'affiliate_url': self.amazon_api.generate_affiliate_url(asin),
                        'image_url': current_info['image_url'],
                        'rating': current_info['rating'],
                        'review_count': current_info['review_count']
                    }
                    
                    print(f"セール検出: {product_info['title']} - {current_info['discount_percentage']:.1f}% OFF")
                    return alert
                else:
                    print(f"最近ツイート済み: {asin}")
            
            return None
            
        except Exception as e:
            print(f"商品価格チェックエラー ({asin}): {e}")
            return None
    
    def _is_sale_worthy(self, current_info: Dict, previous_price: Dict = None) -> bool:
        """セール投稿に値するかどうか判定"""
        try:
            # 価格が設定されていない場合はスキップ
            if not current_info['price']:
                return False
            
            # 最大価格制限チェック
            if current_info['price'] > self.max_price * 100:  # 円単位に変換
                return False
            
            # 割引率チェック
            if current_info['discount_percentage'] and current_info['discount_percentage'] >= self.discount_threshold:
                return True
            
            # 前回価格との比較（大幅な価格下落）
            if previous_price and previous_price['price']:
                price_drop_percentage = ((previous_price['price'] - current_info['price']) / previous_price['price']) * 100
                if price_drop_percentage >= self.discount_threshold:
                    return True
            
            # 特定のキーワードを含む商品の特別判定
            # （例：ゲーム、家電などの人気カテゴリ）
            if self._is_popular_category(current_info):
                if current_info['discount_percentage'] and current_info['discount_percentage'] >= 15:
                    return True
            
            return False
            
        except Exception as e:
            print(f"セール判定エラー: {e}")
            return False
    
    def _calculate_price_change(self, current_info: Dict, previous_price: Dict = None) -> Dict:
        """価格変動を計算"""
        if not previous_price or not previous_price['price']:
            return {'amount': 0, 'percentage': 0}
        
        amount_change = previous_price['price'] - current_info['price']
        percentage_change = (amount_change / previous_price['price']) * 100
        
        return {
            'amount': amount_change,
            'percentage': round(percentage_change, 2)
        }
    
    def _is_popular_category(self, product_info: Dict) -> bool:
        """人気カテゴリかどうか判定"""
        popular_keywords = [
            'ゲーム', 'game', 'nintendo', 'playstation', 'xbox',
            '家電', 'electronics', 'スマートフォン', 'smartphone', 'iphone',
            'パソコン', 'pc', 'laptop', 'ノートパソコン',
            'カメラ', 'camera', 'レンズ',
            'ヘッドホン', 'headphone', 'イヤホン',
            'タブレット', 'tablet', 'ipad',
            'スマートウォッチ', 'smartwatch', 'apple watch'
        ]
        
        title = product_info.get('title', '').lower()
        category = product_info.get('category', '').lower()
        brand = product_info.get('brand', '').lower()
        
        search_text = f"{title} {category} {brand}"
        
        return any(keyword.lower() in search_text for keyword in popular_keywords)
    
    def search_and_add_products(self, keywords: str, category: str = None, 
                               max_results: int = 10) -> int:
        """キーワードで商品を検索して監視対象に追加"""
        try:
            products = self.amazon_api.search_products(keywords, category, max_results)
            added_count = 0
            
            for product in products:
                # セール対象になりそうな商品のみ追加
                if product['price'] and product['price'] <= self.max_price * 100:
                    success = self.add_product_to_watch(
                        asin=product['asin'],
                        keywords=keywords
                    )
                    if success:
                        added_count += 1
            
            print(f"検索結果から {added_count} 個の商品を監視対象に追加しました")
            return added_count
            
        except Exception as e:
            print(f"商品検索・追加エラー: {e}")
            return 0
    
    def get_monitoring_stats(self) -> Dict:
        """監視統計情報を取得"""
        try:
            watched_products = self.db.get_watched_products()
            
            stats = {
                'total_watched_products': len(watched_products),
                'active_products': len(watched_products),
                'last_check_time': datetime.now().isoformat(),
                'discount_threshold': self.discount_threshold,
                'max_price': self.max_price
            }
            
            return stats
            
        except Exception as e:
            print(f"統計情報取得エラー: {e}")
            return {}

