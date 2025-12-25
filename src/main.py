import sys
import json
from pathlib import Path

from .font_checker import FontChecker
from .hanzi_grid_renderer import HanziGridRenderer
from .utils import count_enclosed_regions


if __name__ == "__main__":
    PROJECT_ROOT = Path(__file__).parent.parent
    DATA_FILE_PATH = PROJECT_ROOT / "data" / "Unihan_IRGSources.txt"
    FONT_FILE_PATH = PROJECT_ROOT / "data" / "NotoSansTC-Thin.ttf"
    OUTPUT_PATH = PROJECT_ROOT / "output" / "output.jsonl"

    checher = FontChecker(FONT_FILE_PATH)
    current_resolution = 512
    target_chars = []
    try:
        with open(DATA_FILE_PATH, "r") as f:
            for line in f:
                line = line.strip().split('\t')
                if line and len(line) == 3 and line[1] == 'kTotalStrokes':
                    char = chr(int(line[0][2:], 16))
                    strokes = int(line[2])
                    target_chars.append((char, strokes))
    except FileNotFoundError:
        print("錯誤：找不到 'text.txt' 檔案。請確保檔案存在於相同目錄中。")
        exit()
    
    try:
        renderer = HanziGridRenderer(FONT_FILE_PATH, current_resolution)
    except FileNotFoundError as e:
        print(e)
        exit()

    total_chars = len(target_chars)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as outfile:
        for i, (char, strokes) in enumerate(target_chars):
            if checher.can_display_char(char):
                grid = renderer.render_char_to_grid(char)
                if grid is not None:
                    stroke_sizes, hole_sizes = count_enclosed_regions(grid, min_area=5)
                    char_area = int(grid.sum())
                    char_data = {
                        "char": char,
                        "strokes": strokes,
                        "char_area": char_area,
                        "stroke_count": len(stroke_sizes),
                        "stroke_areas": stroke_sizes,
                        "hole_count": len(hole_sizes),
                        "hole_areas": hole_sizes
                    }
                    outfile.write(json.dumps(char_data, ensure_ascii=False) + "\n")
            
            if (i + 1) % 100 == 0 or (i + 1) == total_chars:
                progress = (i + 1) / total_chars * 100
                sys.stdout.write(f"\rProcessing: {i + 1}/{total_chars} ({progress:.1f}%)")
                sys.stdout.flush()
        sys.stdout.write("\n")