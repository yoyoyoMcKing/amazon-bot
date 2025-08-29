import os
import requests
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from io import BytesIO
from typing import Dict, Optional, Tuple
import random

class ImageProcessor:
    def __init__(self, temp_dir: str = "./temp"):
        self.temp_dir = temp_dir
        os.makedirs(self.temp_dir, exist_ok=True)
        
        # フォントパスの設定
        self.font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        if not os.path.exists(self.font_path):
            self.font_path = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
    
    def download_product_image(self, image_url: str, asin: str) -> Optional[str]:
        """商品画像をダウンロード"""
        try:
            if not image_url:
                print("画像URLが指定されていません")
                return None
            
            response = requests.get(image_url, timeout=10)
            if response.status_code != 200:
                print(f"画像ダウンロードエラー: ステータスコード {response.status_code}")
                return None
            
            # 画像を保存
            image_path = os.path.join(self.temp_dir, f"{asin}.jpg")
            with open(image_path, 'wb') as f:
                f.write(response.content)
            
            print(f"画像を保存しました: {image_path}")
            return image_path
            
        except Exception as e:
            print(f"画像ダウンロードエラー: {e}")
            return None
    
    def create_sale_image(self, product_data: Dict) -> Optional[str]:
        """セール情報付き画像を作成"""
        try:
            asin = product_data['asin']
            image_url = product_data['image_url']
            discount_percentage = product_data.get('discount_percentage', 0)
            current_price = product_data['current_price'] // 100  # 円単位に変換
            
            # 商品画像をダウンロード
            product_image_path = self.download_product_image(image_url, asin)
            if not product_image_path:
                return None
            
            # 画像を読み込み
            with Image.open(product_image_path) as img:
                # 正方形にリサイズ
                img = self._resize_to_square(img, 800)
                
                # セール情報を追加
                img = self._add_sale_overlay(img, discount_percentage, current_price)
                
                # 保存
                output_path = os.path.join(self.temp_dir, f"{asin}_sale.jpg")
                img.save(output_path, quality=95)
                
                print(f"セール画像を作成しました: {output_path}")
                return output_path
                
        except Exception as e:
            print(f"セール画像作成エラー: {e}")
            return None
    
    def _resize_to_square(self, img: Image.Image, size: int) -> Image.Image:
        """画像を正方形にリサイズ"""
        width, height = img.size
        
        # 正方形にするための新しいサイズを計算
        if width > height:
            left = (width - height) // 2
            top = 0
            right = left + height
            bottom = height
        else:
            top = (height - width) // 2
            left = 0
            bottom = top + width
            right = width
        
        # トリミング
        img = img.crop((left, top, right, bottom))
        
        # リサイズ
        img = img.resize((size, size), Image.LANCZOS)
        
        return img
    
    def _add_sale_overlay(self, img: Image.Image, discount_percentage: float, 
                         price: int) -> Image.Image:
        """セール情報のオーバーレイを追加"""
        width, height = img.size
        draw = ImageDraw.Draw(img)
        
        # 割引率に応じた色を設定
        if discount_percentage >= 50:
            color = (255, 0, 0, 230)  # 赤（50%以上の割引）
        elif discount_percentage >= 30:
            color = (255, 50, 0, 230)  # オレンジ（30%以上の割引）
        else:
            color = (0, 150, 0, 230)  # 緑（通常のセール）
        
        # 割引バッジを描画
        if discount_percentage > 0:
            badge_size = width // 4
            badge_pos = (width - badge_size - 10, 10)
            self._draw_discount_badge(draw, badge_pos, badge_size, discount_percentage, color)
        
        # 価格バナーを描画
        banner_height = height // 6
        banner_pos = (0, height - banner_height)
        self._draw_price_banner(draw, banner_pos, width, banner_height, price)
        
        return img
    
    def _draw_discount_badge(self, draw: ImageDraw.Draw, pos: Tuple[int, int], 
                            size: int, discount: float, color: Tuple[int, int, int, int]):
        """割引バッジを描画"""
        x, y = pos
        
        # 円形バッジ
        draw.ellipse([x, y, x + size, y + size], fill=color)
        
        # テキスト
        try:
            font_size = size // 3
            font = ImageFont.truetype(self.font_path, font_size)
            
            text = f"{discount:.0f}%"
            text_off = "OFF"
            
            # テキスト位置を計算
            text_width = draw.textlength(text, font=font)
            text_off_width = draw.textlength(text_off, font=font)
            
            text_x = x + (size - text_width) // 2
            text_y = y + size // 3
            
            text_off_x = x + (size - text_off_width) // 2
            text_off_y = y + size // 3 + font_size
            
            # テキスト描画
            draw.text((text_x, text_y), text, fill=(255, 255, 255), font=font)
            draw.text((text_off_x, text_off_y), text_off, fill=(255, 255, 255), font=font)
            
        except Exception as e:
            print(f"テキスト描画エラー: {e}")
    
    def _draw_price_banner(self, draw: ImageDraw.Draw, pos: Tuple[int, int], 
                          width: int, height: int, price: int):
        """価格バナーを描画"""
        x, y = pos
        
        # 半透明の黒いバナー
        draw.rectangle([x, y, x + width, y + height], fill=(0, 0, 0, 180))
        
        # 価格テキスト
        try:
            font_size = height // 2
            font = ImageFont.truetype(self.font_path, font_size)
            
            text = f"¥{price:,}"
            
            # テキスト位置を計算
            text_width = draw.textlength(text, font=font)
            text_x = x + (width - text_width) // 2
            text_y = y + (height - font_size) // 2
            
            # テキスト描画
            draw.text((text_x, text_y), text, fill=(255, 255, 255), font=font)
            
        except Exception as e:
            print(f"価格テキスト描画エラー: {e}")
    
    def create_collage(self, image_paths: list, title: str = "今日のおすすめセール") -> Optional[str]:
        """複数画像のコラージュを作成"""
        try:
            if not image_paths:
                return None
            
            # 画像数に応じてグリッドサイズを決定
            n = len(image_paths)
            if n <= 2:
                cols, rows = n, 1
            elif n <= 4:
                cols, rows = 2, 2
            elif n <= 6:
                cols, rows = 3, 2
            else:
                cols, rows = 3, 3
                image_paths = image_paths[:9]  # 最大9枚まで
            
            # 各画像のサイズ
            img_width = 300
            img_height = 300
            
            # コラージュのサイズ
            width = cols * img_width
            height = rows * img_height + 100  # タイトル用の余白
            
            # 新しい画像を作成
            collage = Image.new('RGB', (width, height), (255, 255, 255))
            
            # タイトルを追加
            draw = ImageDraw.Draw(collage)
            try:
                font = ImageFont.truetype(self.font_path, 40)
                title_width = draw.textlength(title, font=font)
                draw.text(((width - title_width) // 2, 30), title, fill=(0, 0, 0), font=font)
            except Exception as e:
                print(f"タイトル描画エラー: {e}")
            
            # 画像を配置
            for i, path in enumerate(image_paths):
                if os.path.exists(path):
                    with Image.open(path) as img:
                        img = img.resize((img_width, img_height), Image.LANCZOS)
                        x = (i % cols) * img_width
                        y = (i // cols) * img_height + 100  # タイトル分ずらす
                        collage.paste(img, (x, y))
            
            # 保存
            timestamp = int(random.random() * 10000)
            output_path = os.path.join(self.temp_dir, f"collage_{timestamp}.jpg")
            collage.save(output_path, quality=90)
            
            return output_path
            
        except Exception as e:
            print(f"コラージュ作成エラー: {e}")
            return None
    
    def cleanup_temp_files(self):
        """一時ファイルを削除"""
        try:
            for filename in os.listdir(self.temp_dir):
                file_path = os.path.join(self.temp_dir, filename)
                if os.path.isfile(file_path):
                    os.unlink(file_path)
            print("一時ファイルを削除しました")
        except Exception as e:
            print(f"一時ファイル削除エラー: {e}")

