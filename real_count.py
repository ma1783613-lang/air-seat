from pathlib import Path
import re

content = Path("air-seat-project/seat_map_page.py").read_text(encoding="utf-8")

def count_seats(key):
    idx = content.find(f"{key}:")
    rows_idx = content.find("rows: [", idx)
    b = 0
    start = -1
    end = -1
    for i in range(rows_idx, len(content)):
        if content[i] == '[':
            b += 1
            if start == -1: start = i
        elif content[i] == ']':
            b -= 1
            if b == 0:
                end = i
                break
    block = content[start:end]
    seats = len(re.findall(r"'[A-Z]'", block))
    rows = len(re.findall(r"row:\s*\d+", block))
    print(f"{key}: {rows} rows, {seats} seats")

count_seats("AA_B77W")
count_seats("KE_B77W")
