import os
import re
from typing import Dict, List, Optional
from amazon_paapi import AmazonApi
from dotenv import load_dotenv

load_dotenv()

class AmazonProductAPI:
    def __init__(self):
        self.access_key = os.getenv('AMAZON_ACCESS_KEY')
        self.secret_key = os.getenv('AMAZON_SECRET_KEY')
        self.partner_tag = os.getenv('AMAZON_PARTNER_TAG')
        self.country = os.getenv('AMAZON_COUNTRY', 'JP')
        
        if not all([self.access_key, self.secret_key, self.partner_tag]):
            raise ValueError("Amazon API認証情報が設定されていません")
        
        self.amazon = AmazonApi(
            key=self.access_key,
            secret=self.secret_key,
            tag=self.partner_tag,
            country=self.country
        )
    
    def get_product_info(self, asin: str) -> Optional[Dict]:
        """ASINから商品情報を取得"""
        try:
            products = self.amazon.get_items(asin)
            if not products or len(products) == 0:
                return None
            
            product = products[0]
            
            # 価格情報を取得
            price_info = self._extract_price_info(product)
            
            # 商品情報を整理
            product_info = {
                'asin': asin,
                'title': product.item_info.title.display_value if product.item_info.title else '',
                'brand': product.item_info.by_line_info.brand.display_value if product.item_info.by_line_info and product.item_info.by_line_info.brand else '',
                'category': self._get_category(product),
                'image_url': product.images.primary.large.url if product.images and product.images.primary else '',
                'product_url': product.detail_page_url,
                'price': price_info['current_price'],
                'original_price': price_info['original_price'],
                'discount_percentage': price_info['discount_percentage'],
                'currency': price_info['currency'],
                'availability': self._get_availability(product),
                'rating': self._get_rating(product),
                'review_count': self._get_review_count(product)
            }
            
            return product_info
            
        except Exception as e:
            print(f"商品情報取得エラー (ASIN: {asin}): {e}")
            return None
    
    def search_products(self, keywords: str, category: str = None, 
                       max_results: int = 10) -> List[Dict]:
        """キーワードで商品を検索"""
        try:
            search_params = {
                'keywords': keywords,
                'item_count': max_results
            }
            
            if category:
                search_params['search_index'] = category
            
            products = self.amazon.search_items(**search_params)
            
            if not products:
                return []
            
            results = []
            for product in products:
                try:
                    price_info = self._extract_price_info(product)
                    
                    product_info = {
                        'asin': product.asin,
                        'title': product.item_info.title.display_value if product.item_info.title else '',
                        'brand': product.item_info.by_line_info.brand.display_value if product.item_info.by_line_info and product.item_info.by_line_info.brand else '',
                        'category': self._get_category(product),
                        'image_url': product.images.primary.large.url if product.images and product.images.primary else '',
                        'product_url': product.detail_page_url,
                        'price': price_info['current_price'],
                        'original_price': price_info['original_price'],
                        'discount_percentage': price_info['discount_percentage'],
                        'currency': price_info['currency'],
                        'availability': self._get_availability(product),
                        'rating': self._get_rating(product),
                        'review_count': self._get_review_count(product)
                    }
                    
                    results.append(product_info)
                    
                except Exception as e:
                    print(f"商品情報処理エラー: {e}")
                    continue
            
            return results
            
        except Exception as e:
            print(f"商品検索エラー: {e}")
            return []
    
    def _extract_price_info(self, product) -> Dict:
        """価格情報を抽出"""
        price_info = {
            'current_price': None,
            'original_price': None,
            'discount_percentage': None,
            'currency': 'JPY'
        }
        
        try:
            # 現在価格を取得
            if product.offers and product.offers.listings:
                listing = product.offers.listings[0]
                if listing.price:
                    price_info['current_price'] = int(listing.price.amount * 100)  # 円単位に変換
                    price_info['currency'] = listing.price.currency
                
                # セール価格がある場合
                if listing.savings:
                    if listing.savings.amount:
                        original_amount = price_info['current_price'] + int(listing.savings.amount * 100)
                        price_info['original_price'] = original_amount
                    
                    if listing.savings.percentage:
                        price_info['discount_percentage'] = float(listing.savings.percentage)
            
            # 割引率を計算（セール情報がない場合）
            if price_info['current_price'] and price_info['original_price'] and not price_info['discount_percentage']:
                discount = ((price_info['original_price'] - price_info['current_price']) / price_info['original_price']) * 100
                price_info['discount_percentage'] = round(discount, 2)
                
        except Exception as e:
            print(f"価格情報抽出エラー: {e}")
        
        return price_info
    
    def _get_category(self, product) -> str:
        """カテゴリ情報を取得"""
        try:
            if product.browse_node_info and product.browse_node_info.browse_nodes:
                return product.browse_node_info.browse_nodes[0].display_name
        except:
            pass
        return ''
    
    def _get_availability(self, product) -> str:
        """在庫状況を取得"""
        try:
            if product.offers and product.offers.listings:
                listing = product.offers.listings[0]
                if listing.availability:
                    return listing.availability.message
        except:
            pass
        return ''
    
    def _get_rating(self, product) -> Optional[float]:
        """評価を取得"""
        try:
            if product.customer_reviews and product.customer_reviews.star_rating:
                return float(product.customer_reviews.star_rating.value)
        except:
            pass
        return None
    
    def _get_review_count(self, product) -> Optional[int]:
        """レビュー数を取得"""
        try:
            if product.customer_reviews and product.customer_reviews.count:
                return int(product.customer_reviews.count)
        except:
            pass
        return None
    
    def extract_asin_from_url(self, url: str) -> Optional[str]:
        """Amazon URLからASINを抽出"""
        patterns = [
            r'/dp/([A-Z0-9]{10})',
            r'/gp/product/([A-Z0-9]{10})',
            r'asin=([A-Z0-9]{10})',
            r'/([A-Z0-9]{10})(?:/|$)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        
        return None
    
    def generate_affiliate_url(self, asin: str) -> str:
        """アフィリエイトURLを生成"""
        base_url = f"https://www.amazon.co.jp/dp/{asin}"
        return f"{base_url}?tag={self.partner_tag}"

