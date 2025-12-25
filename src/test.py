import matplotlib.font_manager as fm

# 列出所有包含 "Noto" 和 "TC" 的字體名稱
font_names = [f.name for f in fm.fontManager.ttflist]
target_fonts = [name for name in font_names if 'noto' in name.lower() and 'tc' in name.lower()]

if target_fonts:
    print("找到了相關的 Noto Sans TC 字體，請嘗試使用以下名稱：")
    for font in set(target_fonts): # 使用 set 去除重複名稱
        print(f"- {font}")
else:
    print("在 matplotlib 的字體清單中找不到任何 Noto Sans TC 相關字體。")
    print("請確認字體是否已為 '所有使用者' 安裝，並嘗試方法 1 重建快取。")