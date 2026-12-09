"""Build and upgrade seat_map_page.py with:
1. High-readability UI overhaul (larger fonts, bold contrast, big 33px seat buttons, 500px pane, clear tables).
2. Mode A: True Passenger First-Person Seated 3D Simulation (eyeline 1.15m, interactive IFE screen with live flight map, folding tray table, legroom pitch modeling 31" vs 36" vs 61", window sky/cloud view, armrests).
"""
import re
from pathlib import Path

path = Path("air-seat-project/seat_map_page.py")
content = path.read_text(encoding="utf-8")

# Let's inspect CSS replacements
# 1. Update split-container & left pane
content = content.replace("grid-template-columns: 460px 1fr;", "grid-template-columns: 500px 1fr;")

# 2. Update seat buttons & rows
old_seat_css = """  /* Seat Row & Seat Buttons */
  .seat-row { display: flex; align-items: center; gap: 3.5px; margin-bottom: 3px; }
  .row-num { width: 22px; font-size: 11px; font-weight: 800; color: var(--text-muted); text-align: center; }
  .win-mark { width: 14px; font-size: 9px; text-align: center; color: var(--cyan); }
  .aisle-space { width: 14px; }

  .seat-btn {
    width: 27px; height: 27px; border-radius: 6px 6px 3px 3px;
    border: 1px solid rgba(148, 163, 184, 0.28); background: var(--bg-card);
    color: #E5E7EB; font-size: 10px; font-weight: 800; cursor: pointer;
    display: inline-flex; align-items: center; justify-content: center;
    position: relative; transition: all 0.15s ease;
  }
  .seat-btn:hover { transform: translateY(-2px) scale(1.08); z-index: 5; box-shadow: 0 4px 12px rgba(0,0,0,0.5); }
  .seat-btn.first { background: #831843; border-color: #F43F5E; color: #FFE4E6; }
  .seat-btn.business { background: #1E3A8A; border-color: #3B82F6; color: #DBEAFE; }
  .seat-btn.peco { background: #581C87; border-color: #A855F7; color: #F3E8FF; }
  .seat-btn.mextra { background: #065F46; border-color: #10B981; color: #D1FAE5; }
  .seat-btn.eco { background: #1F2937; border-color: #4B5563; }
  .seat-btn.missing-win { border-color: #EF4444; }
  .seat-btn.selected { background: var(--gold-light) !important; color: #000 !important; border-color: #FFF !important; transform: scale(1.12); z-index: 10; box-shadow: 0 0 14px var(--gold-light); }"""

new_seat_css = """  /* Seat Row & Seat Buttons (대폭 가독성 향상: 34px 대형 버튼, 13.5px 선명한 행 번호) */
  .seat-row { display: flex; align-items: center; gap: 5px; margin-bottom: 5px; }
  .row-num { width: 30px; font-size: 13.5px; font-weight: 900; color: #F3F4F6; text-align: center; }
  .win-mark { width: 18px; font-size: 12px; text-align: center; color: var(--cyan); }
  .aisle-space { width: 18px; }

  .seat-btn {
    width: 34px; height: 34px; border-radius: 8px 8px 4px 4px;
    border: 1.5px solid rgba(148, 163, 184, 0.4); background: var(--bg-card);
    color: #FFFFFF; font-size: 12px; font-weight: 900; cursor: pointer;
    display: inline-flex; align-items: center; justify-content: center;
    position: relative; transition: all 0.15s ease;
    box-shadow: 0 2px 5px rgba(0,0,0,0.4);
  }
  .seat-btn:hover { transform: translateY(-3px) scale(1.12); z-index: 5; box-shadow: 0 6px 16px rgba(0,0,0,0.6); }
  .seat-btn.first { background: #9D174D; border-color: #FB7185; color: #FFF; }
  .seat-btn.business { background: #1E40AF; border-color: #60A5FA; color: #FFF; }
  .seat-btn.peco { background: #6B21A8; border-color: #C084FC; color: #FFF; }
  .seat-btn.mextra { background: #047857; border-color: #34D399; color: #FFF; }
  .seat-btn.eco { background: #1F2937; border-color: #6B7280; color: #F3F4F6; }
  .seat-btn.missing-win { border-color: #EF4444; border-width: 2px; }
  .seat-btn.selected { background: var(--gold-light) !important; color: #000 !important; border-color: #FFF !important; transform: scale(1.18); z-index: 10; box-shadow: 0 0 16px var(--gold-light); }"""

content = content.replace(old_seat_css, new_seat_css)

# 3. Update right pane typography & tables
old_right_css = """  /* Right Panel: SeatMaps.com Aircraft & Class Info */
  .right-info-pane {
    background: var(--bg-panel); overflow-y: auto; padding: 24px;
    display: flex; flex-direction: column; gap: 20px;
  }
  .ac-headline { display: flex; align-items: flex-start; justify-content: space-between; gap: 16px; flex-wrap: wrap; }
  .ac-title { font-size: 22px; font-weight: 900; margin: 0; color: #fff; }
  .ac-subtitle { font-size: 13px; color: var(--text-muted); margin-top: 4px; }
  .total-seats-badge {
    background: rgba(217, 119, 6, 0.2); border: 1px solid var(--gold);
    color: var(--gold-light); padding: 6px 14px; border-radius: 999px;
    font-size: 13px; font-weight: 800;
  }

  /* Capacity Summary Bar */
  .capacity-bar {
    display: flex; height: 10px; border-radius: 999px; overflow: hidden; margin: 12px 0 6px;
    background: #374151; width: 100%;
  }
  .cap-seg { height: 100%; }
  .cap-labels { display: flex; gap: 12px; flex-wrap: wrap; font-size: 11.5px; font-weight: 700; }
  .cap-dot { width: 10px; height: 10px; border-radius: 2px; display: inline-block; margin-right: 4px; }

  /* Cabin Class Specs Table (SeatMaps.com Style) */
  .specs-card {
    background: var(--bg-card); border: 1px solid var(--border);
    border-radius: 14px; padding: 18px;
  }
  .specs-card-title { font-size: 15px; font-weight: 800; margin-bottom: 14px; display: flex; align-items: center; justify-content: space-between; }
  .specs-table { width: 100%; border-collapse: collapse; font-size: 12.5px; }
  .specs-table th { text-align: left; padding: 8px 10px; color: var(--text-muted); border-bottom: 1px solid var(--border); font-weight: 700; font-size: 11.5px; }
  .specs-table td { padding: 12px 10px; border-bottom: 1px solid rgba(148, 163, 184, 0.1); font-weight: 600; }
  .specs-table tr:last-child td { border-bottom: none; }
  .specs-class-name { font-weight: 800; display: flex; align-items: center; gap: 6px; }"""

new_right_css = """  /* Right Panel: SeatMaps.com Aircraft & Class Info (시원하고 또렷한 가독성) */
  .right-info-pane {
    background: var(--bg-panel); overflow-y: auto; padding: 28px 32px;
    display: flex; flex-direction: column; gap: 24px;
  }
  .ac-headline { display: flex; align-items: flex-start; justify-content: space-between; gap: 16px; flex-wrap: wrap; }
  .ac-title { font-size: 26px; font-weight: 900; margin: 0; color: #FFFFFF; letter-spacing: -0.3px; }
  .ac-subtitle { font-size: 15px; color: #E2E8F0; margin-top: 6px; font-weight: 600; line-height: 1.5; }
  .total-seats-badge {
    background: rgba(217, 119, 6, 0.25); border: 1.5px solid var(--gold-light);
    color: var(--gold-light); padding: 7px 18px; border-radius: 999px;
    font-size: 15px; font-weight: 900;
  }

  /* Capacity Summary Bar */
  .capacity-bar {
    display: flex; height: 12px; border-radius: 999px; overflow: hidden; margin: 14px 0 8px;
    background: #374151; width: 100%;
  }
  .cap-seg { height: 100%; }
  .cap-labels { display: flex; gap: 16px; flex-wrap: wrap; font-size: 13.5px; font-weight: 800; color: #F3F4F6; }
  .cap-dot { width: 12px; height: 12px; border-radius: 3px; display: inline-block; margin-right: 5px; }

  /* Cabin Class Specs Table (SeatMaps.com Style) */
  .specs-card {
    background: var(--bg-card); border: 1.5px solid var(--border);
    border-radius: 16px; padding: 22px; box-shadow: 0 4px 20px rgba(0,0,0,0.3);
  }
  .specs-card-title { font-size: 18px; font-weight: 900; margin-bottom: 16px; display: flex; align-items: center; justify-content: space-between; color: #FFF; }
  .specs-table { width: 100%; border-collapse: collapse; font-size: 14px; }
  .specs-table th { text-align: left; padding: 12px 12px; color: var(--gold-light); border-bottom: 2px solid var(--border); font-weight: 900; font-size: 13.5px; }
  .specs-table td { padding: 14px 12px; border-bottom: 1px solid rgba(148, 163, 184, 0.15); font-weight: 600; color: #F8FAFC; }
  .specs-table tr:hover td { background: rgba(255,255,255,0.03); }
  .specs-table tr:last-child td { border-bottom: none; }
  .specs-class-name { font-weight: 900; font-size: 14.5px; display: flex; align-items: center; gap: 8px; }"""

content = content.replace(old_right_css, new_right_css)

path.write_text(content, encoding="utf-8")
print("CSS updated successfully!")
