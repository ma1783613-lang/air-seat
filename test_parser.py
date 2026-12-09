from pathlib import Path

path = Path("air-seat-project/seat_map_page.py")
content = path.read_text(encoding="utf-8")

# Let's count seats properly in python
def count_layout(rows_str):
    import re
    return len(re.findall(r"'[A-Z]'", rows_str))

print("Script ready.")
