import os
import json
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from sklearn.linear_model import LinearRegression

# --- 設定 ---
# 檔案路徑
DATA_PATH = 'output/output.jsonl'
FIGURE_DIR = 'output/figures/'
FIGURE_PATH = os.path.join(FIGURE_DIR, 'strokes_vs_area_relationship.png')

# 繪圖設定
FONT_NAME = 'Noto Sans TC'
N_EXTREME = 30 # 要標示的極端字元數量

def load_data(path: str) -> pd.DataFrame:
    """從 JSONL 檔案讀取資料並轉換為 pandas DataFrame"""
    print(f"正在從 {path} 讀取資料...")
    records = []
    with open(path, 'r', encoding='utf-8') as f:
        for line in f:
            records.append(json.loads(line))
    
    df = pd.DataFrame(records)
    
    # 計算 stroke_areas 的總和
    df['sum_stroke_areas'] = df['stroke_areas'].apply(sum)
    
    print(f"成功讀取 {len(df)} 筆資料。")
    return df

def find_extreme_chars(df: pd.DataFrame, n: int) -> pd.DataFrame:
    """使用線性迴歸找出偏離趨勢最遠的 n 個字元"""
    print(f"正在找出 {n} 個極端字元...")
    # 準備模型需要的資料
    X = df[['strokes']]
    y = df['sum_stroke_areas']
    
    # 訓練線性迴歸模型
    model = LinearRegression()
    model.fit(X, y)
    
    # 預測並計算殘差 (實際值 - 預測值)
    predictions = model.predict(X)
    df['residuals'] = np.abs(y - predictions)
    
    # 找出殘差最大的 n 個字元
    extreme_df = df.sort_values(by='residuals', ascending=False).head(n)
    
    return extreme_df

def plot_relationship(df: pd.DataFrame, extreme_df: pd.DataFrame):
    """繪製 strokes 和 sum_stroke_areas 的關係圖"""
    print("正在繪製圖表...")
    
    # --- 設定中文字體 ---
    plt.rcParams['font.sans-serif'] = [FONT_NAME]
    plt.rcParams['axes.unicode_minus'] = False  # 解決負號顯示問題

    # --- 建立圖表 ---
    plt.figure(figsize=(20, 12))
    
    # 繪製主散佈圖與迴歸線
    ax = sns.regplot(
        x='strokes',
        y='sum_stroke_areas',
        data=df,
        scatter_kws={'alpha': 0.3, 's': 20, 'color': 'gray'}, # 主散佈點樣式
        line_kws={'color': 'blue', 'lw': 2}, # 迴歸線樣式
        label='所有字元'
    )
    
    # 疊加強調極端值
    sns.scatterplot(
        x='strokes',
        y='sum_stroke_areas',
        data=extreme_df,
        color='red',
        s=100, # 較大的點
        edgecolor='black',
        zorder=10, # 確保在最上層
        label=f'極端 {N_EXTREME} 字元'
    )

    # --- 在圖上標註極端字元 ---
    for i, row in extreme_df.iterrows():
        plt.text(
            x=row['strokes'] + 0.2, # x 座標微調
            y=row['sum_stroke_areas'], # y 座標
            s=row['char'], # 標註的文字
            fontdict={'size': 14} # 字體大小
        )
        
    # --- 設定圖表標題與標籤 ---
    plt.title(f'字元筆劃數 vs. 筆劃總面積關係圖 (資料量: {len(df)})', fontsize=24, pad=20)
    plt.xlabel('筆劃數 (strokes)', fontsize=16)
    plt.ylabel('筆劃總面積 (sum of stroke_areas)', fontsize=16)
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.legend()
    
    # --- 儲存圖檔 ---
    # 確保輸出目錄存在
    os.makedirs(FIGURE_DIR, exist_ok=True)
    plt.savefig(FIGURE_PATH, dpi=300, bbox_inches='tight')
    
    print(f"圖表已成功儲存至: {FIGURE_PATH}")
    # plt.show() # 如果需要即時顯示圖表，可以取消這行的註解

def main():
    """主執行函數"""
    # 1. 載入資料
    df = load_data(DATA_PATH)
    
    # 2. 找出極端字元
    extreme_df = find_extreme_chars(df.copy(), N_EXTREME)
    
    # 3. 繪製並儲存圖表
    plot_relationship(df, extreme_df)
    
    # 4. 在終端機列出極端字元資訊
    print("\n" + "="*50)
    print(f"偏離趨勢最遠的 {N_EXTREME} 個字元：")
    print("="*50)
    print(extreme_df[['char', 'strokes', 'sum_stroke_areas', 'residuals']].round(2).to_string(index=False))
    print("="*50)

if __name__ == '__main__':
    # 確認字體是否存在
    try:
        from matplotlib.font_manager import findfont, FontProperties
        findfont(FontProperties(family=FONT_NAME))
    except ValueError:
        print(f"錯誤：找不到字體 '{FONT_NAME}'。請確認系統已安裝此字體，或在程式碼中更換為其他已安裝的中文字體（如 'KaiTi', 'SimHei' 等）。")
        exit()
        
    main()