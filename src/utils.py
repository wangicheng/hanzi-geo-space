import numpy as np
from scipy.ndimage import label

def count_enclosed_regions(grid: np.ndarray, min_area: int = 1):
    """
    計算二值網格中的封閉區域和筆劃區域的面積。
    
    Args:
        grid (np.ndarray): 輸入的二值網格 (0=背景, 1=筆劃)。
        min_area (int): 一個封閉區域被計入所需的最小像素面積。預設為 1。

    Returns:
        tuple: 一個包含兩個列表的元組 (stroke_sizes, hole_sizes)。
               stroke_sizes: 筆劃區域的面積列表。
               hole_sizes: 符合條件的封閉區域面積列表。
    """
    # --- 計算筆劃區域 (Strokes) ---
    stroke_labeled_array, num_stroke_features = label(grid, structure=np.ones((3, 3)))
    stroke_component_sizes = np.bincount(stroke_labeled_array.ravel())
    stroke_sizes = [int(s) for s in stroke_component_sizes[1:] if int(s) >= min_area]

    # --- 計算封閉區域 (Holes) ---
    inverted_grid = 1 - grid
    hole_labeled_array, num_hole_features = label(inverted_grid, structure=np.ones((3, 3)))    
    hole_component_sizes = np.bincount(hole_labeled_array.ravel())
    hole_sizes = [int(s) for s in hole_component_sizes[2:] if int(s) >= min_area]
            
    return stroke_sizes, hole_sizes