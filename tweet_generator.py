import random
import re
from typing import Dict, List
from datetime import datetime

class TweetGenerator:
    def __init__(self):
        self.sale_emojis = ['🔥', '💥', '⚡', '🎯', '💰', '🛒', '✨', '🎉', '📢', '🚨']
        self.category_emojis = {
            'ゲーム': ['🎮', '🕹️', '🎯'],
            'game': ['🎮', '🕹️', '🎯'],
            'nintendo': ['🎮', '🕹️'],
            'playstation': ['🎮', '🕹️'],
            'xbox': ['🎮', '🕹️'],
            '家電': ['⚡', '🔌', '💡'],
            'electronics': ['⚡', '🔌', '💡'],
            'スマートフォン': ['📱', '📲'],
            'smartphone': ['📱', '📲'],
            'iphone': ['📱', '🍎'],
            'パソコン': ['💻', '🖥️'],
            'pc': ['💻', '🖥️'],
            'laptop': ['💻'],
            'カメラ': ['📷', '📸'],
            'camera': ['📷', '📸'],
            'ヘッドホン': ['🎧', '🎵'],
            'headphone': ['🎧', '🎵'],
            'イヤホン': ['🎧', '🎵'],
            'タブレット': ['📱', '💻'],
            'tablet': ['📱', '💻'],
            'ipad': ['📱', '🍎'],
            'スマートウォッチ': ['⌚', '📱'],
            'smartwatch': ['⌚', '📱'],
            'apple watch': ['⌚', '🍎']
        }
        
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
            "破格の安さ"
        ]
        
        self.urgency_phrases = [
            "今すぐチェック",
            "お見逃しなく",
            "在庫限り",
            "期間限定",
            "数量限定",
            "売り切れ注意",
            "急いで",
            "今がチャンス",
            "見逃し厳禁",
            "タイムセール中"
        ]
        
        self.hashtags = [
            '#Amazon', '#セール', '#特価', '#お買い得', '#激安',
            '#タイムセール', '#限定価格', '#アマゾン', '#ショッピング',
            '#節約', '#お得情報', '#価格急落', '#割引'
        ]
    
    def generate_sale_tweet(self, alert_data: Dict) -> str:
        """セールアラートツイートを生成"""
        try:
            product_info = alert_data['product_info']
            discount_percentage = alert_data.get('discount_percentage', 0)
            current_price = alert_data['current_price']
            original_price = alert_data.get('original_price')
            affiliate_url = alert_data['affiliate_url']
            
            # 商品タイトルを短縮
            title = self._shorten_title(product_info['title'])
            
            # カテゴリに応じた絵文字を選択
            category_emoji = self._get_category_emoji(product_info)
            sale_emoji = random.choice(self.sale_emojis)
            
            # 価格情報を整形
            price_text = self._format_price(current_price, original_price, discount_percentage)
            
            # セールフレーズを選択
            sale_phrase = random.choice(self.sale_phrases)
            urgency_phrase = random.choice(self.urgency_phrases)
            
            # ハッシュタグを選択
            selected_hashtags = self._select_hashtags(product_info, discount_percentage)
            
            # ツイート本文を構築
            tweet_parts = []
            
            # メインメッセージ
            tweet_parts.append(f"{sale_emoji} {sale_phrase} {category_emoji}")
            tweet_parts.append(f"\\n\\n{title}")
            tweet_parts.append(f"\\n{price_text}")
            
            # レビュー情報があれば追加
            if alert_data.get('rating') and alert_data.get('review_count'):
                rating = alert_data['rating']
                review_count = alert_data['review_count']
                stars = '⭐' * int(rating)
                tweet_parts.append(f"\\n{stars} ({review_count}件のレビュー)")
            
            # 緊急性を追加
            tweet_parts.append(f"\\n\\n{urgency_phrase}！")
            
            # URL
            tweet_parts.append(f"\\n{affiliate_url}")
            
            # ハッシュタグ
            if selected_hashtags:
                tweet_parts.append(f"\\n\\n{' '.join(selected_hashtags)}")
            
            tweet_text = ''.join(tweet_parts)
            
            # 文字数制限チェック（280文字）
            if len(tweet_text) > 280:
                tweet_text = self._truncate_tweet(tweet_text, affiliate_url, selected_hashtags)
            
            return tweet_text
            
        except Exception as e:
            print(f"ツイート生成エラー: {e}")
            return self._generate_simple_tweet(alert_data)
    
    def _shorten_title(self, title: str, max_length: int = 50) -> str:
        """商品タイトルを短縮"""
        if len(title) <= max_length:
            return title
        
        # 不要な文字を除去
        title = re.sub(r'\\[.*?\\]', '', title)  # [ブランド名]などを除去
        title = re.sub(r'\\(.*?\\)', '', title)  # (詳細)などを除去
        title = title.strip()
        
        if len(title) <= max_length:
            return title
        
        # 単語境界で切り詰め
        words = title.split()
        shortened = ""
        for word in words:
            if len(shortened + word) <= max_length - 3:
                shortened += word + " "
            else:
                break
        
        return shortened.strip() + "..."
    
    def _get_category_emoji(self, product_info: Dict) -> str:
        """カテゴリに応じた絵文字を取得"""
        title = product_info.get('title', '').lower()
        brand = product_info.get('brand', '').lower()
        category = product_info.get('category', '').lower()
        
        search_text = f"{title} {brand} {category}"
        
        for keyword, emojis in self.category_emojis.items():
            if keyword.lower() in search_text:
                return random.choice(emojis)
        
        return random.choice(['🛍️', '📦', '🎁'])
    
    def _format_price(self, current_price: int, original_price: int = None, 
                     discount_percentage: float = None) -> str:
        """価格情報を整形"""
        current_yen = current_price // 100
        
        if original_price and discount_percentage:
            original_yen = original_price // 100
            return f"💰 {current_yen:,}円 (通常{original_yen:,}円) {discount_percentage:.0f}%OFF"
        elif discount_percentage:
            return f"💰 {current_yen:,}円 ({discount_percentage:.0f}%OFF)"
        else:
            return f"💰 {current_yen:,}円"
    
    def _select_hashtags(self, product_info: Dict, discount_percentage: float) -> List[str]:
        """適切なハッシュタグを選択"""
        selected = ['#Amazon', '#セール']
        
        # 割引率に応じたハッシュタグ
        if discount_percentage >= 50:
            selected.append('#激安')
        elif discount_percentage >= 30:
            selected.append('#特価')
        else:
            selected.append('#お買い得')
        
        # カテゴリ別ハッシュタグ
        title = product_info.get('title', '').lower()
        brand = product_info.get('brand', '').lower()
        
        if any(keyword in title for keyword in ['ゲーム', 'game', 'nintendo', 'playstation']):
            selected.append('#ゲーム')
        elif any(keyword in title for keyword in ['iphone', 'smartphone', 'スマートフォン']):
            selected.append('#スマホ')
        elif any(keyword in title for keyword in ['pc', 'パソコン', 'laptop']):
            selected.append('#PC')
        elif any(keyword in title for keyword in ['camera', 'カメラ']):
            selected.append('#カメラ')
        
        # ブランド別ハッシュタグ
        if 'apple' in brand:
            selected.append('#Apple')
        elif 'sony' in brand:
            selected.append('#Sony')
        elif 'nintendo' in brand:
            selected.append('#Nintendo')
        
        # 最大5個まで
        return selected[:5]
    
    def _truncate_tweet(self, tweet_text: str, affiliate_url: str, hashtags: List[str]) -> str:
        """ツイートを280文字以内に切り詰め"""
        # URL分を考慮（Twitterは自動的に短縮される）
        url_length = 23  # Twitter短縮URL長
        hashtag_text = ' '.join(hashtags)
        
        available_length = 280 - url_length - len(hashtag_text) - 10  # 余裕を持たせる
        
        # 本文を切り詰め
        lines = tweet_text.split('\\n')
        truncated_lines = []
        current_length = 0
        
        for line in lines:
            if affiliate_url in line or any(tag in line for tag in hashtags):
                continue
            
            if current_length + len(line) <= available_length:
                truncated_lines.append(line)
                current_length += len(line)
            else:
                break
        
        # 再構築
        result = '\\n'.join(truncated_lines)
        result += f"\\n{affiliate_url}"
        if hashtag_text:
            result += f"\\n\\n{hashtag_text}"
        
        return result
    
    def _generate_simple_tweet(self, alert_data: Dict) -> str:
        """シンプルなツイートを生成（エラー時のフォールバック）"""
        try:
            product_info = alert_data['product_info']
            discount_percentage = alert_data.get('discount_percentage', 0)
            current_price = alert_data['current_price']
            affiliate_url = alert_data['affiliate_url']
            
            title = self._shorten_title(product_info['title'], 30)
            price_yen = current_price // 100
            
            tweet = f"🔥 セール情報\\n\\n{title}\\n💰 {price_yen:,}円"
            
            if discount_percentage:
                tweet += f" ({discount_percentage:.0f}%OFF)"
            
            tweet += f"\\n\\n{affiliate_url}\\n\\n#Amazon #セール #お買い得"
            
            return tweet
            
        except Exception as e:
            print(f"シンプルツイート生成エラー: {e}")
            return "セール情報をお届けします！ #Amazon #セール"
    
    def generate_daily_summary_tweet(self, sale_count: int, best_deals: List[Dict]) -> str:
        """日次サマリーツイートを生成"""
        try:
            emoji = random.choice(['📊', '📈', '💹'])
            
            tweet = f"{emoji} 本日のセール情報まとめ\\n\\n"
            tweet += f"🔍 チェックした商品: {sale_count}件\\n"
            
            if best_deals:
                tweet += "\\n🏆 注目のお買い得商品:\\n"
                for i, deal in enumerate(best_deals[:3], 1):
                    title = self._shorten_title(deal['product_info']['title'], 25)
                    discount = deal.get('discount_percentage', 0)
                    tweet += f"{i}. {title} ({discount:.0f}%OFF)\\n"
            
            tweet += "\\n💡 お得な情報を見逃さないよう、フォロー&通知ONをお願いします！"
            tweet += "\\n\\n#Amazon #セール情報 #お買い得 #節約"
            
            return tweet
            
        except Exception as e:
            print(f"サマリーツイート生成エラー: {e}")
            return "本日もお得な情報をお届けしました！ #Amazon #セール"

