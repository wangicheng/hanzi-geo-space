import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
file_path = PROJECT_ROOT / "output" / "output.jsonl"

parsed_data = []
with open(file_path, 'r', encoding='utf-8') as file:
    for line in file:
        try:
            data = json.loads(line)
            parsed_data.append(data)
        except json.JSONDecodeError:
            continue

sorted_data = sorted(
    parsed_data, 
    key=lambda item: (item['stroke_count']),
    reverse=True
)

# 輸出前 50 筆結果
for item in sorted_data[:50]:
    print(f"{item}")
