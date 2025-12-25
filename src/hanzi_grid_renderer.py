import numpy as np
from PIL import Image, ImageDraw, ImageFont

class HanziGridRenderer:
    """
    負責將漢字字元渲染成網格的類別。
    在初始化時預載入字體和創建 Pillow 圖像/繪圖物件，以提高重複渲染的效率。
    """
    def __init__(self, font_path: str, resolution: int = 200):
        self.font_path = font_path
        self.resolution = resolution
        self.canvas_size = int(resolution * 1.3)

        try:
            self.font = ImageFont.truetype(self.font_path, self.resolution)
        except IOError:
            raise FileNotFoundError(f"錯誤：無法載入字體 {self.font_path}。請檢查路徑是否正確。")

        self.img = Image.new('1', (self.canvas_size, self.canvas_size), color=0)
        self.draw = ImageDraw.Draw(self.img)

    def render_char_to_grid(self, char: str):
        """
        使用 Pillow 庫將字元渲染至二維陣列。
        """
        self.draw.rectangle((0, 0, self.canvas_size, self.canvas_size), fill=0)

        self.draw.text((self.canvas_size // 2, self.canvas_size // 2), char, font=self.font, fill=1, anchor="mm")

        img_array = np.array(self.img, dtype=np.int8)

        return img_array
