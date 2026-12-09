import re
from pathlib import Path

content = Path("air-seat-project/seat_map_page.py").read_text(encoding="utf-8")
for fid in ["AA_B77W", "KE_B77W"]:
    m = re.search(fid + r":\s*\{.*?rows:\s*\[(.*?)\]\s*\}", content, re.DOTALL)
    if m:
        seats = len(re.findall(r"'[A-Z]'", m.group(1)))
        print(f"{fid} seats: {seats}")
