import os
import tweepy
from typing import Dict, Optional
from dotenv import load_dotenv

load_dotenv()

class TwitterAPI:
    def __init__(self):
        self.api_key = os.getenv('TWITTER_API_KEY')
        self.api_secret = os.getenv('TWITTER_API_SECRET')
        self.access_token = os.getenv('TWITTER_ACCESS_TOKEN')
        self.access_token_secret = os.getenv('TWITTER_ACCESS_TOKEN_SECRET')
        
        if not all([self.api_key, self.api_secret, self.access_token, self.access_token_secret]):
            raise ValueError("Twitter API認証情報が設定されていません")
        
        # Twitter API v1.1 (tweepy v4)
        auth = tweepy.OAuthHandler(self.api_key, self.api_secret)
        auth.set_access_token(self.access_token, self.access_token_secret)
        self.api = tweepy.API(auth, wait_on_rate_limit=True)
        
        # Twitter API v2
        self.client = tweepy.Client(
            consumer_key=self.api_key,
            consumer_secret=self.api_secret,
            access_token=self.access_token,
            access_token_secret=self.access_token_secret,
            wait_on_rate_limit=True
        )
    
    def post_tweet(self, text: str, image_path: str = None) -> Optional[Dict]:
        """ツイートを投稿"""
        try:
            if image_path and os.path.exists(image_path):
                # 画像付きツイート
                media = self.api.media_upload(image_path)
                response = self.client.create_tweet(text=text, media_ids=[media.media_id])
            else:
                # テキストのみツイート
                response = self.client.create_tweet(text=text)
            
            if response.data:
                tweet_info = {
                    'tweet_id': response.data['id'],
                    'text': text,
                    'success': True
                }
                print(f"ツイート投稿成功: {response.data['id']}")
                return tweet_info
            else:
                print("ツイート投稿に失敗しました")
                return None
                
        except Exception as e:
            print(f"ツイート投稿エラー: {e}")
            return None
    
    def verify_credentials(self) -> bool:
        """認証情報を確認"""
        try:
            user = self.api.verify_credentials()
            if user:
                print(f"Twitter認証成功: @{user.screen_name}")
                return True
            else:
                print("Twitter認証に失敗しました")
                return False
        except Exception as e:
            print(f"Twitter認証エラー: {e}")
            return False
    
    def get_rate_limit_status(self) -> Dict:
        """API制限状況を取得"""
        try:
            rate_limit = self.api.get_rate_limit_status()
            return {
                'tweets': rate_limit['resources']['statuses']['/statuses/update'],
                'media_upload': rate_limit['resources']['media']['/media/upload']
            }
        except Exception as e:
            print(f"レート制限取得エラー: {e}")
            return {}
    
    def delete_tweet(self, tweet_id: str) -> bool:
        """ツイートを削除"""
        try:
            response = self.client.delete_tweet(tweet_id)
            if response.data and response.data['deleted']:
                print(f"ツイート削除成功: {tweet_id}")
                return True
            else:
                print(f"ツイート削除失敗: {tweet_id}")
                return False
        except Exception as e:
            print(f"ツイート削除エラー: {e}")
            return False

