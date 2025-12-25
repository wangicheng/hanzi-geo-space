from fontTools.ttLib import TTFont

class FontChecker:
    """
    用於檢查給定字體檔案是否支援特定 Unicode 字元的類別。
    字體檔案在初始化時只會被載入一次。
    """
    
    def __init__(self, ttf_file_path):
        """
        初始化 FontChecker，並載入指定的字體檔案及其 CMap。

        :param ttf_file_path: .ttf 或 .otf 字體檔案的路徑 (string)。
        """
        self.ttf_file_path = ttf_file_path
        self._cmap_dict = self._load_font_cmap()
        self._is_ready = self._cmap_dict is not None

    def _load_font_cmap(self):
        """
        私有方法：載入 TTF 字體檔案並提取 Unicode CMap 字典。
        """
        try:
            # 使用 TTFont 載入字體
            font = TTFont(self.ttf_file_path)
        except Exception as e:
            print(f"錯誤：無法載入字體檔案 {self.ttf_file_path}. 原因: {e}")
            return None

        unicode_cmap = None
        # 尋找標準的 Unicode CMap 表 (Platform ID: 3, Encoding ID: 1 for Windows Unicode)
        for table in font['cmap'].tables:
            if table.platformID == 3 and table.platEncID == 1:
                unicode_cmap = table.cmap
                break
                
        # 如果沒有找到標準的 Unicode CMap，則嘗試其他可用的 CMap (通常在舊字體中)
        if not unicode_cmap and font['cmap'].tables:
             # 選取第一個可用的 CMap
            unicode_cmap = font['cmap'].tables[0].cmap

        # 由於 CMap 已經被提取到一個 Python 字典中，我們可以安全地關閉 TTFont 物件以釋放資源。
        font.close() 
        return unicode_cmap

    def is_ready(self):
        """
        檢查字體是否成功載入並準備好進行查詢。
        """
        return self._is_ready

    def can_display_char(self, char):
        """
        檢查給定的單個字元 (char) 是否存在於已載入字體的 CMap 中。

        :param char: 要檢查的單個字元 (string)。
        :return: 如果字體中存在該字元的字形且不是 .notdef，則返回 True；否則返回 False。
        """
        if not self._is_ready:
            print("錯誤：字體未成功載入，無法查詢。")
            return False

        try:
            # 1. 將字元轉換為 Unicode 編碼點
            codepoint = ord(char)
        except TypeError:
            print("錯誤：輸入的不是單個字元。")
            return False

        # 2. 檢查 Unicode 編碼點是否在 CMap 字典的鍵中 (O(1) 快速查詢)
        if codepoint in self._cmap_dict:
            glyph_name = self._cmap_dict[codepoint]
            # 3. 排除映射到標準缺字字形 .notdef 的情況
            return glyph_name != '.notdef'
        
        # 如果不在 CMap 中，則不能顯示
        return False

# --- 範例使用 ---
if __name__ == '__main__':
    # 替換成您實際的字體檔案路徑
    FONT_PATH = 'NotoSansTC-Thin.ttf' 

    # 1. 初始化 (載入字體，只會執行一次)
    print(f"正在載入字體：{FONT_PATH}...")
    checker = FontChecker(FONT_PATH)
    
    if checker.is_ready():
        print("字體載入成功。")
        
        # 2. 開始重複查詢 (高速查詢)
        chars_to_check = ['你', '好', '我', '𬬱', 'A', '乙', '§']
        
        for char in chars_to_check:
            result = checker.can_display_char(char)
            print(f"字元 '{char}' 是否能被顯示: {result}")
            
        # 3. 後續所有對 can_display_char 的呼叫都是高速的
        print("\n進行第二次高速查詢...")
        result_final = checker.can_display_char('測')
        print(f"字元 '測' 是否能被顯示: {result_final}")
    else:
        print("無法初始化 FontChecker，請檢查字體檔案路徑和權限。")