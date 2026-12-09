import re
from pathlib import Path

path = Path("air-seat-project/seat_map_page.py")
content = path.read_text(encoding="utf-8")

# Let's find AA_B77W rows block by finding 'rows: [' and the matching ']'
def replace_rows_for_key(text, key, new_rows_list):
    key_idx = text.find(f"{key}:")
    if key_idx == -1:
        print(f"Key {key} not found")
        return text
    
    rows_idx = text.find("rows: [", key_idx)
    # Find matching ']' for 'rows: ['
    bracket_count = 0
    in_rows = False
    start_pos = -1
    end_pos = -1
    
    for i in range(rows_idx, len(text)):
        if text[i] == '[':
            bracket_count += 1
            if not in_rows:
                in_rows = True
                start_pos = i
        elif text[i] == ']':
            bracket_count -= 1
            if in_rows and bracket_count == 0:
                end_pos = i + 1
                break
                
    if start_pos != -1 and end_pos != -1:
        print(f"Found rows block for {key}: length={end_pos - start_pos}")
        return text[:start_pos] + "[\n" + new_rows_list + "\n    ]" + text[end_pos:]
    else:
        print(f"Could not find matching bracket for {key}")
        return text

# AA_B77W 304 seats
aa_rows = """      { type: 'cabin_header', label: 'FLAGSHIP FIRST CLASS (1-2-1) · 8석' },
      { row: 1, classKey: 'first', layout: ['A', null, 'D', 'G', null, 'J'] },
      { row: 2, classKey: 'first', layout: ['A', null, 'D', 'G', null, 'J'] },
      { type: 'divider', label: 'GALLEY & LAVATORY 1' },
      { type: 'cabin_header', label: 'FLAGSHIP BUSINESS CLASS (1-2-1 역헤링본) · 52석' },
      { row: 3, classKey: 'business', layout: ['A', null, 'D', 'G', null, 'J'] },
      { row: 4, classKey: 'business', layout: ['A', null, 'D', 'G', null, 'J'] },
      { type: 'divider', label: 'EXIT DOOR 2 & LAVATORY' },
      { row: 5, classKey: 'business', layout: ['A', null, 'D', 'G', null, 'J'] },
      { row: 6, classKey: 'business', layout: ['A', null, 'D', 'G', null, 'J'] },
      { row: 7, classKey: 'business', layout: ['A', null, 'D', 'G', null, 'J'] },
      { row: 8, classKey: 'business', layout: ['A', null, 'D', 'G', null, 'J'] },
      { row: 9, classKey: 'business', layout: ['A', null, 'D', 'G', null, 'J'] },
      { row: 10, classKey: 'business', layout: ['A', null, 'D', 'G', null, 'J'] },
      { row: 11, classKey: 'business', layout: ['A', null, 'D', 'G', null, 'J'] },
      { row: 12, classKey: 'business', missingWin: ['A', 'J'], layout: ['A', null, 'D', 'G', null, 'J'] },
      { row: 13, classKey: 'business', layout: ['A', null, 'D', 'G', null, 'J'] },
      { row: 14, classKey: 'business', layout: ['A', null, 'D', 'G', null, 'J'] },
      { row: 15, classKey: 'business', layout: ['A', null, 'D', 'G', null, 'J'] },
      { type: 'wing_start', label: 'MAIN WING FRONT (주날개 전방 시작)' },
      { type: 'divider', label: 'GALLEY & LAVATORY 2' },
      { type: 'cabin_header', label: 'PREMIUM ECONOMY (2-4-2) · 28석' },
      { row: 16, classKey: 'peco', layout: ['A', 'C', null, 'D', 'E', 'F', 'H', null, 'J', 'L'] },
      { row: 17, classKey: 'peco', layout: ['A', 'C', null, 'D', 'E', 'F', 'H', null, 'J', 'L'] },
      { row: 18, classKey: 'peco', layout: ['A', 'C', null, 'D', 'E', 'F', 'H', null, 'J', 'L'] },
      { row: 19, classKey: 'peco', layout: [null, null, null, 'D', 'E', 'F', 'H', null, null, null] },
      { type: 'divider', label: 'EXIT DOOR 3' },
      { type: 'cabin_header', label: 'MAIN CABIN EXTRA & MAIN CABIN (3-4-3) · 216석' },
      { row: 20, classKey: 'mextra', isExit: true, layout: ['A', 'B', 'C', null, 'D', 'E', 'F', 'G', null, 'H', 'J', 'L'] },
      { row: 21, classKey: 'mextra', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', 'G', null, 'H', 'J', 'L'] },
      { row: 22, classKey: 'mextra', layout: [null, null, null, 'D', 'E', 'F', 'G', null, null, null] },
      { row: 23, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', 'G', null, 'H', 'J', 'L'] },
      { row: 24, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', 'G', null, 'H', 'J', 'L'] },
      { row: 25, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', 'G', null, 'H', 'J', 'L'] },
      { row: 26, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', 'G', null, 'H', 'J', 'L'] },
      { row: 27, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', 'G', null, 'H', 'J', 'L'] },
      { type: 'divider', label: 'LAVATORY & EXIT DOOR 4' },
      { row: 28, classKey: 'mextra', isExit: true, layout: ['A', 'B', 'C', null, 'D', 'E', 'F', 'G', null, 'H', 'J', 'L'] },
      { row: 29, classKey: 'eco', missingWin: ['A', 'L'], layout: ['A', 'B', 'C', null, 'D', 'E', 'F', 'G', null, 'H', 'J', 'L'] },
      { row: 30, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', 'G', null, 'H', 'J', 'L'] },
      { row: 31, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', 'G', null, 'H', 'J', 'L'] },
      { row: 32, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', 'G', null, 'H', 'J', 'L'] },
      { row: 33, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', 'G', null, 'H', 'J', 'L'] },
      { row: 34, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', 'G', null, 'H', 'J', 'L'] },
      { row: 35, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', 'G', null, 'H', 'J', 'L'] },
      { row: 36, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', 'G', null, 'H', 'J', 'L'] },
      { row: 37, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', 'G', null, 'H', 'J', 'L'] },
      { row: 38, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', 'G', null, 'H', 'J', 'L'] },
      { row: 39, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', 'G', null, 'H', 'J', 'L'] },
      { type: 'wing_end', label: 'MAIN WING REAR (주날개 플랩 후방 끝)' },
      { row: 40, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', 'G', null, 'H', 'J', 'L'] },
      { row: 41, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', 'G', null, 'H', 'J', 'L'] },
      { row: 42, classKey: 'eco', layout: [null, 'B', 'C', null, 'D', 'E', 'F', 'G', null, 'H', 'J', null] },
      { row: 43, classKey: 'eco', layout: [null, 'B', 'C', null, 'D', 'E', 'F', 'G', null, 'H', 'J', null] },
      { row: 44, classKey: 'eco', layout: [null, null, null, 'D', 'E', 'F', 'G', null, null, null] },
      { type: 'divider', label: 'REAR GALLEY & LAVATORIES' }"""

# KE_B77W 277 seats
ke_rows = """      { type: 'cabin_header', label: 'KOSMO SUITE 2.0 FIRST (1-2-1) · 8석' },
      { row: 1, classKey: 'first', layout: ['A', null, 'D', 'E', null, 'J'] },
      { row: 2, classKey: 'first', layout: ['A', null, 'D', 'E', null, 'J'] },
      { type: 'divider', label: 'GALLEY & LAVATORY 1' },
      { type: 'cabin_header', label: 'PRESTIGE SUITE BUSINESS (2-2-2 APEX) · 42석' },
      { row: 7, classKey: 'business', layout: ['A', 'B', null, 'D', 'E', null, 'H', 'J'] },
      { row: 8, classKey: 'business', layout: ['A', 'B', null, 'D', 'E', null, 'H', 'J'] },
      { row: 9, classKey: 'business', layout: ['A', 'B', null, 'D', 'E', null, 'H', 'J'] },
      { row: 10, classKey: 'business', layout: ['A', 'B', null, 'D', 'E', null, 'H', 'J'] },
      { type: 'divider', label: 'EXIT DOOR 2' },
      { row: 11, classKey: 'business', layout: ['A', 'B', null, 'D', 'E', null, 'H', 'J'] },
      { row: 12, classKey: 'business', layout: ['A', 'B', null, 'D', 'E', null, 'H', 'J'] },
      { row: 14, classKey: 'business', layout: ['A', 'B', null, 'D', 'E', null, 'H', 'J'] },
      { type: 'wing_start', label: 'MAIN WING FRONT (주날개 전방)' },
      { type: 'divider', label: 'GALLEY & LAVATORY 2' },
      { type: 'cabin_header', label: 'NEW ECONOMY CLASS (3-3-3 여유 피치) · 227석' },
      { row: 28, classKey: 'eco', isExit: true, layout: ['A', 'B', 'C', null, 'D', 'E', 'F', null, 'G', 'H', 'J'] },
      { row: 29, classKey: 'eco', missingWin: ['A', 'J'], layout: ['A', 'B', 'C', null, 'D', 'E', 'F', null, 'G', 'H', 'J'] },
      { row: 30, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', null, 'G', 'H', 'J'] },
      { row: 31, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', null, 'G', 'H', 'J'] },
      { row: 32, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', null, 'G', 'H', 'J'] },
      { row: 33, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', null, 'G', 'H', 'J'] },
      { row: 34, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', null, 'G', 'H', 'J'] },
      { row: 35, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', null, 'G', 'H', 'J'] },
      { row: 36, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', null, 'G', 'H', 'J'] },
      { row: 37, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', null, 'G', 'H', 'J'] },
      { row: 38, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', null, 'G', 'H', 'J'] },
      { row: 39, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', null, 'G', 'H', 'J'] },
      { type: 'divider', label: 'EXIT DOOR 3 & LAVATORIES' },
      { row: 40, classKey: 'eco', isExit: true, layout: ['A', 'B', 'C', null, 'D', 'E', 'F', null, 'G', 'H', 'J'] },
      { row: 41, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', null, 'G', 'H', 'J'] },
      { row: 42, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', null, 'G', 'H', 'J'] },
      { row: 43, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', null, 'G', 'H', 'J'] },
      { row: 44, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', null, 'G', 'H', 'J'] },
      { row: 45, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', null, 'G', 'H', 'J'] },
      { row: 46, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', null, 'G', 'H', 'J'] },
      { row: 47, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', null, 'G', 'H', 'J'] },
      { type: 'wing_end', label: 'MAIN WING REAR (주날개 후방 끝)' },
      { row: 48, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', null, 'G', 'H', 'J'] },
      { row: 49, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', null, 'G', 'H', 'J'] },
      { row: 50, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', null, 'G', 'H', 'J'] },
      { row: 51, classKey: 'eco', layout: [null, 'B', 'C', null, 'D', 'E', 'F', null, 'G', 'H', null] },
      { row: 52, classKey: 'eco', layout: [null, 'B', 'C', null, 'D', 'E', 'F', null, 'G', 'H', null] },
      { row: 53, classKey: 'eco', layout: [null, null, null, 'D', 'E', 'F', null, null, null, null] },
      { type: 'divider', label: 'REAR GALLEY & LAVATORIES' }"""

content = replace_rows_for_key(content, "AA_B77W", aa_rows)
content = replace_rows_for_key(content, "KE_B77W", ke_rows)

path.write_text(content, encoding="utf-8")
print("Full replacement complete!")
