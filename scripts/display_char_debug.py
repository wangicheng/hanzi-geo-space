import matplotlib.pyplot as plt
import matplotlib as mpl
import numpy as np
from pathlib import Path
from scipy.ndimage import label # 引入 label 函數

# 假設這些模組在你的專案結構中
from src.font_checker import FontChecker
from src.hanzi_grid_renderer import HanziGridRenderer

# 設定 Matplotlib 的字體
mpl.rcParams['font.family'] = 'Microsoft JhengHei'

# ====================================================================
# 1. 分析函數 (從問題中提供)
# ====================================================================
def count_enclosed_regions(grid: np.ndarray, min_area: int = 1):
    """
    計算二值網格中的封閉區域和筆劃區域的面積，並返回標記陣列。
    """
    # --- 計算筆劃區域 (Strokes) ---
    stroke_labeled_array, num_stroke_features = label(grid, structure=np.ones((3, 3)))
    stroke_component_sizes = np.bincount(stroke_labeled_array.ravel())
    stroke_sizes = [int(s) for s in stroke_component_sizes if int(s) >= min_area]

    # --- 計算封閉區域 (Holes) ---
    inverted_grid = 1 - grid
    hole_labeled_array, num_hole_features = label(inverted_grid, structure=np.ones((3, 3)))    
    hole_component_sizes = np.bincount(hole_labeled_array.ravel())
    # 這裡我們只傳回標記陣列和組件數量 (用於除錯顯示)
    
    # 為了顯示，我們主要需要 labeled array
    return stroke_labeled_array, hole_labeled_array, num_stroke_features, num_hole_features

# ====================================================================
# 2. 輔助功能：網格顯示 (用於除錯)
# ====================================================================
def display_grid(grid: np.ndarray, char_label: str, title_suffix: str = "原始網格"):
    """
    顯示給定字元網格的視覺化效果。
    """
    plt.figure(figsize=(5, 5))
    # 'gray_r' 讓 0 顯示為白色 (背景)，1 顯示為黑色 (筆畫)
    plt.imshow(grid, cmap='gray_r', origin='upper')
    plt.title(f"字元: {char_label} ({title_suffix})", fontsize=16)
    plt.axis('off') # 隱藏座標軸
    # plt.show() # 稍後統一顯示

def display_labeled_regions(labeled_array: np.ndarray, char_label: str, region_type: str, num_features: int):
    """
    顯示標記後的連通組件，每個組件用不同顏色表示。
    """
    plt.figure(figsize=(5, 5))
    # 選擇一個用於區分不同組件的顏色圖
    # 'tab20' 或 'nipy_spectral' 適合區分多個標籤
    # 由於標籤 0 是背景，我們需要一個顏色圖來讓 0 顯示為白色/黑色，非 0 顯示為彩色
    
    # 創建一個顏色圖，讓標籤 0 (背景) 顯示為透明或特定的顏色
    cmap = 'nipy_spectral' # 選擇一個鮮豔的顏色圖
    
    # 標籤 0 設為 0，所以不需要特別處理顏色圖
    plt.imshow(labeled_array, cmap=cmap, origin='upper')

    # 顯示顏色棒，幫助區分標籤
    cbar = plt.colorbar(shrink=0.8)
    cbar.set_label('連通組件標籤 (Label ID)')
    
    plt.title(f"字元: {char_label} - {region_type} 區塊 ({num_features} 個)", fontsize=16)
    plt.axis('off')

# ====================================================================
# 3. 主執行區塊
# ====================================================================
if __name__ == "__main__":
    PROJECT_ROOT = Path(__file__).parent.parent
    FONT_FILE_PATH = PROJECT_ROOT / "data" / "NotoSansTC-Thin.ttf"
    current_resolution = 256
    checher = FontChecker(FONT_FILE_PATH)
    
    # 設定您想顯示的字元
    CHAR_TO_DISPLAY = "亀" # 選擇一個有筆劃和孔洞的字元

    if not checher.can_display_char(CHAR_TO_DISPLAY):
        print(f"FontChecker 判斷無法顯示 {CHAR_TO_DISPLAY} 字元")

    try:
        renderer = HanziGridRenderer(FONT_FILE_PATH, current_resolution)
    except FileNotFoundError as e:
        print(e)
        exit()

    print(f"正在渲染並顯示字元: '{CHAR_TO_DISPLAY}' 的原始網格...")
    grid = renderer.render_char_to_grid(CHAR_TO_DISPLAY)
    
    if grid is not None:
        # 1. 顯示原始網格
        display_grid(grid, CHAR_TO_DISPLAY)

        # 2. 進行連通組件分析 (使用您提供的函數)
        stroke_labeled_array, hole_labeled_array, num_stroke_features, num_hole_features = \
            count_enclosed_regions(grid, min_area=1)
        
        print("-" * 30)
        print(f"分析結果：")
        print(f" - 筆劃 (Strokes) 數量: {num_stroke_features} 個")
        print(f" - 封閉區域/背景 (Holes/Background) 數量: {num_hole_features} 個")
        print("-" * 30)

        # 3. 顯示筆劃區塊
        display_labeled_regions(
            stroke_labeled_array, 
            CHAR_TO_DISPLAY, 
            "筆劃 (Strokes)", 
            num_stroke_features
        )
        
        # 4. 顯示封閉區域/背景區塊
        display_labeled_regions(
            hole_labeled_array, 
            CHAR_TO_DISPLAY, 
            "封閉區域/背景 (Holes)", 
            num_hole_features
        )

        # 統一顯示所有圖形
        plt.show()

    else:
        print(f"無法渲染字元 '{CHAR_TO_DISPLAY}'。")