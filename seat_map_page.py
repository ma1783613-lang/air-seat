"""[V181.0] AIR-SEAT: SeatMaps.com 스타일 좌우 2분할 2D 배치도 & 3DSeatMapVR (Etihad) 360° 1인칭 가상 뷰어."""


def render_seat_map_html() -> str:
    return """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no">
<title>항공기 좌석 배치도 & 360° 가상 뷰어 · AIR-SEAT V1.8 OFFICIAL</title>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard/dist/web/static/pretendard.css">
<style>
  :root {
    --bg-main: #050B14;
    --bg-panel: #0A1324;
    --bg-card: rgba(15, 23, 42, 0.85);
    --border: rgba(148, 163, 184, 0.22);
    --border-glow: rgba(56, 189, 248, 0.35);
    --gold: #D97706;
    --gold-light: #FBBF24;
    --cyan: #38BDF8;
    --text-primary: #F8FAFC;
    --text-muted: #94A3B8;
    --first-color: #831843;
    --biz-color: #1E3A8A;
    --peco-color: #581C87;
    --mextra-color: #065F46;
    --eco-color: #1F2937;
  }
  * { box-sizing: border-box; -webkit-tap-highlight-color: transparent; }
  html, body {
    margin: 0; padding: 0; width: 100%; height: 100%;
    background: var(--bg-main); color: var(--text-primary);
    font-family: 'Pretendard', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    overflow: hidden;
  }

  /* Top Modern Navigation Bar */
  .header-bar {
    min-height: 60px; border-bottom: 1px solid var(--border);
    display: flex; align-items: center; justify-content: space-between;
    padding: 8px 20px; background: rgba(10, 19, 36, 0.95);
    backdrop-filter: blur(16px); z-index: 40; position: relative;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.4);
    flex-wrap: wrap; gap: 10px;
  }
  .brand-logo {
    display: flex; align-items: center; gap: 8px; font-weight: 900; font-size: 17px;
    color: #FFFFFF; letter-spacing: -0.3px;
  }
  .version-tag {
    background: linear-gradient(135deg, #F59E0B, #D97706);
    color: #000000;
    font-size: 11px;
    font-weight: 900;
    padding: 2.5px 8px;
    border-radius: 6px;
    letter-spacing: 0.5px;
    box-shadow: 0 0 12px rgba(245, 158, 11, 0.45);
    margin-left: 4px;
  }
  .ac-selector {
    background: #0F172A; border: 1.5px solid var(--border-glow); color: #F8FAFC;
    padding: 8px 16px; border-radius: 12px; font-weight: 800; font-size: 13.5px; outline: none;
    cursor: pointer; box-shadow: 0 2px 8px rgba(0,0,0,0.3); transition: all 0.2s;
  }
  .ac-selector:hover, .ac-selector:focus { border-color: #38BDF8; box-shadow: 0 0 12px rgba(56, 189, 248, 0.35); }
  .header-actions { display: flex; align-items: center; gap: 10px; }
  .btn-pill {
    padding: 7px 14px; border-radius: 999px; font-size: 12.5px; font-weight: 800;
    cursor: pointer; border: 1px solid var(--border); background: rgba(30, 41, 59, 0.8); color: var(--text-primary);
    display: inline-flex; align-items: center; gap: 6px; text-decoration: none; transition: all 0.2s;
  }
  .btn-pill.gold {
    background: linear-gradient(135deg, #F59E0B, #D97706); color: #000; border-color: #FBBF24;
    box-shadow: 0 0 12px rgba(245, 158, 11, 0.35);
  }
  .btn-pill:hover { transform: translateY(-1px); border-color: var(--cyan); }

  /* Main Split Layout: Left 2D Seatmap + Right Specs Panel */
  .split-container {
    display: grid; grid-template-columns: 500px 1fr;
    height: calc(100% - 60px); width: 100%; position: relative;
  }
  @media (max-width: 900px) {
    html, body { overflow: auto; height: auto; }
    .split-container { grid-template-columns: 1fr; height: auto; overflow: visible; }
    .left-seatmap-pane { max-height: 70vh; border-right: none; border-bottom: 1px solid var(--border); }
    .ac-selector { width: 100%; }
    .header-actions { width: 100%; flex-wrap: wrap; }
  }

  /* Left Panel: 2D Fuselage Seatmap (SeatMaps.com 스타일 클린 에어로 디자인) */
  .left-seatmap-pane {
    border-right: 1px solid var(--border); background: #070B14;
    display: flex; flex-direction: column; overflow: hidden; position: relative;
  }
  .seatmap-scroll-area {
    flex: 1; overflow-y: auto; padding: 24px 8px 60px;
    display: flex; flex-direction: column; align-items: center; gap: 3px;
    scrollbar-width: thin; scrollbar-color: #38BDF8 #0F172A;
  }

  /* Aircraft Fuselage Outline (SeatMaps.com 정통 유선형 동체 셸) */
  .fuselage-wrapper {
    display: flex; flex-direction: column; align-items: center;
    padding: 0 10px; position: relative;
  }
  .nose-cone {
    width: min(350px, 94%); height: 60px;
    border: 2px solid rgba(56, 189, 248, 0.4); border-bottom: none;
    border-radius: 120px 120px 0 0;
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    background: linear-gradient(180deg, rgba(56, 189, 248, 0.14) 0%, rgba(15, 23, 42, 0.4) 100%);
    margin-bottom: 6px; position: relative;
  }
  .cockpit-windows {
    display: flex; gap: 4px; margin-bottom: 4px;
  }
  .cockpit-win {
    width: 14px; height: 8px; border-radius: 2px 2px 1px 1px;
    background: #38BDF8; box-shadow: 0 0 8px rgba(56, 189, 248, 0.6);
  }
  .cockpit-win.center { width: 16px; height: 10px; }
  .nose-title {
    font-size: 10.5px; font-weight: 800; color: #94A3B8; letter-spacing: 1px; text-transform: uppercase;
  }
  .tail-cone {
    width: min(350px, 94%); height: 45px;
    border: 2px solid rgba(56, 189, 248, 0.3); border-top: none;
    border-radius: 0 0 90px 90px;
    display: flex; align-items: center; justify-content: center;
    font-size: 10.5px; font-weight: 800; color: #94A3B8; letter-spacing: 1px;
    background: linear-gradient(180deg, rgba(15, 23, 42, 0.4) 0%, rgba(56, 189, 248, 0.1) 100%);
    margin-top: 14px;
  }

  .cabin-divider {
    width: min(350px, 95%); padding: 7px 14px; margin: 8px 0;
    background: rgba(30, 41, 59, 0.7); border: 1px dashed rgba(148, 163, 184, 0.3);
    border-radius: 10px; font-size: 11.5px; font-weight: 800; color: #E2E8F0;
    display: flex; align-items: center; justify-content: space-between;
  }
  .cabin-header-tag {
    width: min(350px, 95%); padding: 6px 12px; margin: 10px 0 4px;
    background: rgba(15, 23, 42, 0.9); border-left: 3px solid #38BDF8;
    border-radius: 0 8px 8px 0; font-size: 11.5px; font-weight: 900; color: #38BDF8;
    letter-spacing: 0.5px;
  }
  .wing-indicator {
    width: min(370px, 98%); height: 26px; margin: 4px 0;
    background: linear-gradient(90deg, rgba(56, 189, 248, 0.25) 0%, transparent 20%, transparent 80%, rgba(56, 189, 248, 0.25) 100%);
    border-top: 1.5px solid rgba(56, 189, 248, 0.4); border-bottom: 1.5px solid rgba(56, 189, 248, 0.4);
    display: flex; align-items: center; justify-content: space-between; padding: 0 10px;
    font-size: 10.5px; font-weight: 800; color: var(--cyan);
  }

  /* Seat Row & Seat Buttons (SeatMaps.com 정통 인체공학적 시트 디자인 + 고대비 시안성) */
  .seatmap-legend-bar {
    padding: 8px 14px; border-bottom: 1px solid var(--border);
    background: rgba(10, 19, 36, 0.96);
    display: flex; flex-wrap: wrap; gap: 6px; align-items: center;
  }
  .legend-chip {
    display: inline-flex; align-items: center; gap: 5px;
    padding: 4px 9px; border-radius: 999px; font-size: 11px; font-weight: 800;
    background: rgba(30, 41, 59, 0.85); border: 1px solid rgba(148, 163, 184, 0.3);
    color: #F1F5F9; cursor: pointer; transition: all 0.15s ease;
  }
  .legend-chip:hover { border-color: var(--cyan); transform: translateY(-1px); }
  .legend-swatch { width: 10px; height: 10px; border-radius: 3px; display: inline-block; }

  .seat-row {
    display: flex; align-items: center; gap: 5px; margin-bottom: 5px;
    position: relative;
  }
  .row-num {
    width: 26px; font-size: 13px; font-weight: 900; color: #CBD5E1; text-align: center;
    user-select: none;
  }
  .fuselage-win-pill {
    width: 5px; height: 20px; border-radius: 3px;
    background: #38BDF8; box-shadow: 0 0 7px rgba(56, 189, 248, 0.7);
    margin: 0 3px; flex-shrink: 0;
  }
  .fuselage-win-pill.missing {
    background: #EF4444; opacity: 0.4; box-shadow: none;
  }
  .aisle-space { width: 18px; }

  .seat-btn {
    width: 36px; height: 38px; border-radius: 9px 9px 5px 5px;
    border: 1.5px solid rgba(148, 163, 184, 0.45); background: #1E293B;
    color: #FFFFFF; font-size: 13px; font-weight: 900; cursor: pointer;
    display: inline-flex; align-items: center; justify-content: center;
    position: relative; transition: all 0.15s cubic-bezier(0.16, 1, 0.3, 1);
    box-shadow: 0 2px 5px rgba(0,0,0,0.45);
  }
  /* 가죽 헤드레스트 밴드 (SeatMaps 스타일) */
  .seat-btn::before {
    content: ''; position: absolute; top: 2px; left: 4px; right: 4px; height: 4px;
    border-radius: 2px; background: rgba(255, 255, 255, 0.32); pointer-events: none;
  }
  .seat-btn:hover {
    transform: translateY(-2px) scale(1.12); z-index: 5;
    box-shadow: 0 6px 16px rgba(56, 189, 248, 0.45); border-color: #38BDF8;
  }
  .seat-btn.first { background: #9D174D; border-color: #FDA4AF; color: #FFF; }
  .seat-btn.business { background: #1D4ED8; border-color: #93C5FD; color: #FFF; }
  .seat-btn.peco { background: #6D28D9; border-color: #D8B4FE; color: #FFF; }
  .seat-btn.mextra { background: #047857; border-color: #6EE7B7; color: #FFF; }
  .seat-btn.eco { background: #1E293B; border-color: #64748B; color: #F8FAFC; }
  .seat-btn.exit-row { box-shadow: inset 0 -3px 0 #10B981, 0 2px 5px rgba(0,0,0,0.45); }
  .seat-btn.missing-win {
    border-color: #F59E0B;
  }
  .seat-btn.missing-win::after {
    content: '•'; position: absolute; top: -5px; right: 1px; font-size: 14px; color: #EF4444;
  }
  .seat-btn.selected {
    background: linear-gradient(135deg, #F59E0B, #D97706) !important;
    color: #000000 !important; border-color: #FFFFFF !important;
    transform: scale(1.18); z-index: 10;
    box-shadow: 0 0 16px rgba(245, 158, 11, 0.8) !important;
  }
  .seat-btn.dimmed { opacity: 0.2; filter: grayscale(0.75); }
  .seat-btn.rating-green { box-shadow: inset 0 -3px 0 #10B981, 0 0 10px rgba(16,185,129,0.55); border-color: #34D399; }
  .seat-btn.rating-red { box-shadow: inset 0 -3px 0 #EF4444; border-color: #F87171; }
  .seat-btn.compared { outline: 2.5px solid #38BDF8; outline-offset: 2px; z-index: 8; }

  /* Smart Filter Bar (AeroLOPA / SeatMaps 추천 필터) */
  .smart-filter-bar {
    padding: 8px 14px; border-bottom: 1px solid var(--border);
    background: rgba(7, 11, 20, 0.96);
    display: flex; flex-wrap: wrap; gap: 6px; align-items: center;
  }
  .filter-chip {
    padding: 4px 10px; border-radius: 999px; font-size: 11px; font-weight: 800;
    background: rgba(30, 41, 59, 0.75); border: 1px solid rgba(148, 163, 184, 0.3);
    color: #CBD5E1; cursor: pointer; transition: all 0.15s ease;
  }
  .filter-chip:hover { border-color: var(--cyan); color: #FFF; }
  .filter-chip.active {
    background: linear-gradient(135deg, #0284C7, #2563EB);
    border-color: #60A5FA; color: #FFFFFF; box-shadow: 0 0 10px rgba(56, 189, 248, 0.4);
  }
  .filter-chip.compare-active {
    background: linear-gradient(135deg, #D97706, #F59E0B);
    border-color: #FDE047; color: #000000;
  }

  /* Compare Drawer & Sunny Side™ */
  .compare-drawer {
    display: none; background: rgba(15, 23, 42, 0.96);
    border: 1.5px solid var(--cyan); border-radius: 16px; padding: 18px;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.55);
  }
  .compare-drawer.active { display: block; }
  .compare-grid {
    display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
    gap: 12px; margin-top: 12px;
  }
  .compare-col {
    background: #0B132B; border: 1px solid rgba(148, 163, 184, 0.25);
    border-radius: 12px; padding: 12px; font-size: 12.5px;
    display: flex; flex-direction: column; gap: 6px;
  }

  /* Photo Lightbox Modal (16:9 고화질 실사 뷰어) */
  #photo-lightbox {
    position: fixed; inset: 0; z-index: 150; background: rgba(2, 6, 23, 0.92);
    backdrop-filter: blur(12px); display: none; align-items: center; justify-content: center;
    padding: 20px;
  }
  #photo-lightbox.active { display: flex; }
  .lightbox-card {
    width: min(920px, 95vw); background: #0A1324; border: 1.5px solid var(--border-glow);
    border-radius: 18px; overflow: hidden; box-shadow: 0 24px 60px rgba(0,0,0,0.85);
  }
  .lightbox-img { width: 100%; max-height: 68vh; object-fit: contain; background: #020617; display: block; }

  /* Right Panel: SeatMaps.com Aircraft & Class Info (시원하고 또렷한 가독성) */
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
  .specs-class-name { font-weight: 900; font-size: 14.5px; display: flex; align-items: center; gap: 8px; }

  /* Gallery Cards (고대비 클래스 뱃지 + 와이드 실사 카드) */
  .gallery-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(235px, 1fr)); gap: 14px; margin-top: 12px; }
  .gallery-item {
    position: relative; border-radius: 12px; overflow: hidden; height: 156px;
    background: #020617; border: 1.5px solid rgba(148, 163, 184, 0.28); cursor: pointer;
    transition: all 0.2s ease; box-shadow: 0 4px 14px rgba(0,0,0,0.4);
  }
  .gallery-item:hover {
    border-color: var(--cyan); transform: translateY(-2px);
    box-shadow: 0 8px 24px rgba(56, 189, 248, 0.3);
  }
  .gallery-item img { width: 100%; height: 100%; object-fit: cover; transition: transform 0.35s ease; }
  .gallery-item:hover img { transform: scale(1.06); }
  .gallery-class-badge {
    position: absolute; top: 8px; left: 8px; padding: 3px 9px; border-radius: 999px;
    font-size: 10px; font-weight: 900; letter-spacing: 0.4px; color: #FFF;
    background: rgba(15, 23, 42, 0.88); border: 1px solid rgba(255,255,255,0.35);
    backdrop-filter: blur(6px);
  }
  .gallery-label {
    position: absolute; bottom: 0; left: 0; right: 0; padding: 18px 10px 8px;
    background: linear-gradient(0deg, rgba(2,6,23,0.94) 0%, rgba(2,6,23,0.6) 60%, transparent 100%);
    font-size: 12px; font-weight: 800; color: #FFFFFF;
    display: flex; justify-content: space-between; align-items: center;
  }

  /* Popular 3D Cabin Views Grid (SeatMaps.com 스크린샷 100% 재현) */
  .popular-3d-grid {
    display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin-top: 10px;
  }
  @media (max-width: 1200px) {
    .popular-3d-grid { grid-template-columns: repeat(2, 1fr); }
  }
  .popular-3d-card {
    background: #0B132B; border: 1.5px solid rgba(148, 163, 184, 0.25);
    border-radius: 12px; overflow: hidden; cursor: pointer; position: relative;
    transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1); display: flex; flex-direction: column;
  }
  .popular-3d-card:hover {
    transform: translateY(-3px); border-color: var(--cyan);
    box-shadow: 0 8px 24px rgba(56, 189, 248, 0.35);
  }
  .popular-3d-thumb {
    width: 100%; height: 96px; object-fit: cover; background: #020617;
    transition: transform 0.3s ease;
  }
  .popular-3d-card:hover .popular-3d-thumb { transform: scale(1.06); }
  .popular-3d-badge {
    position: absolute; top: 6px; right: 6px;
    background: rgba(15, 23, 42, 0.88); border: 1px solid rgba(255, 255, 255, 0.4);
    color: #FFF; border-radius: 999px; padding: 2px 7px;
    font-size: 9.5px; font-weight: 800; display: flex; align-items: center; gap: 3px;
    backdrop-filter: blur(4px); box-shadow: 0 2px 6px rgba(0,0,0,0.5);
  }
  .popular-3d-title-wrap {
    padding: 8px 10px; background: rgba(10, 19, 36, 0.95);
  }
  .popular-3d-airline {
    font-weight: 900; color: #FFFFFF; font-size: 12.5px;
  }
  .popular-3d-aircraft {
    font-size: 10.5px; color: #94A3B8; margin-top: 2px;
    white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
  }

  /* =========================================================================
     3DSeatMapVR (Etihad Style) Fullscreen 1인칭 360° VR Overlay
     ========================================================================= */
  #vr-overlay {
    position: fixed; inset: 0; z-index: 100;
    background: #070D19; display: none; flex-direction: column;
    opacity: 0; transform: scale(0.92);
    transition: opacity 0.3s ease, transform 0.34s cubic-bezier(0.22, 1, 0.36, 1);
  }
  #vr-overlay.active { display: flex; opacity: 1; transform: scale(1); }

  #vr-canvas-container { position: absolute; inset: 0; width: 100%; height: 100%; cursor: grab; }
  #vr-canvas-container:active { cursor: grabbing; }

  /* Top Bar in VR */
  .vr-top-bar {
    position: absolute; top: 0; left: 0; right: 0; z-index: 110;
    padding: 16px 20px 24px;
    background: linear-gradient(180deg, rgba(7, 13, 25, 0.95) 0%, rgba(7, 13, 25, 0.72) 65%, rgba(7, 13, 25, 0) 100%);
    display: flex; align-items: center; justify-content: space-between; pointer-events: none;
    flex-wrap: wrap; gap: 10px;
  }
  .vr-top-bar > * { pointer-events: auto; }
  .vr-back-btn {
    padding: 8px 16px; border-radius: 999px; border: 1.5px solid var(--gold);
    background: rgba(15, 23, 42, 0.95); color: #fff; font-size: 13px; font-weight: 800;
    cursor: pointer; display: inline-flex; align-items: center; gap: 7px;
    backdrop-filter: blur(12px); box-shadow: 0 4px 16px rgba(0,0,0,0.5);
    transition: all 0.2s ease;
  }
  .vr-back-btn:hover { background: var(--gold); color: #000; transform: translateX(-3px); }
  .vr-seat-pill {
    background: rgba(15, 23, 42, 0.92); border: 1.5px solid var(--gold);
    padding: 8px 16px; border-radius: 999px; backdrop-filter: blur(12px);
    display: flex; align-items: center; gap: 8px; font-weight: 800; font-size: 14px;
    color: var(--gold-light); box-shadow: 0 8px 24px rgba(0,0,0,0.6);
  }
  .vr-close-btn {
    width: 42px; height: 42px; border-radius: 50%; border: 1.5px solid rgba(255,255,255,0.3);
    background: rgba(15, 23, 42, 0.9); color: #fff; font-size: 18px; font-weight: 900;
    cursor: pointer; display: flex; align-items: center; justify-content: center;
    backdrop-filter: blur(10px); transition: all 0.2s ease;
  }
  .vr-close-btn:hover { background: #EF4444; border-color: #EF4444; transform: scale(1.08); }

  /* 360 Zone Dropdown Menu */
  .zone-menu-popup {
    display: none; position: absolute; top: calc(100% + 8px); right: 0;
    background: rgba(15, 23, 42, 0.96); border: 1.5px solid var(--gold);
    border-radius: 12px; padding: 6px; min-width: 200px;
    backdrop-filter: blur(16px); box-shadow: 0 12px 32px rgba(0,0,0,0.7); z-index: 130;
  }
  .zone-menu-popup.open { display: block; }
  .zone-menu-popup div {
    padding: 9px 12px; font-size: 12px; font-weight: 700; color: #E2E8F0;
    border-radius: 8px; cursor: pointer; transition: background 0.15s ease;
  }
  .zone-menu-popup div:hover { background: var(--gold); color: #000; }

  /* Bottom Controls in VR */
  .vr-bottom-bar {
    position: absolute; bottom: 20px; left: 50%; transform: translateX(-50%); z-index: 110;
    display: flex; align-items: center; gap: 8px; pointer-events: auto; flex-wrap: wrap; justify-content: center;
  }
  .vr-nav-btn {
    padding: 9px 16px; border-radius: 999px; border: 1px solid var(--border);
    background: rgba(15, 23, 42, 0.88); color: #fff; font-size: 12px; font-weight: 800;
    cursor: pointer; backdrop-filter: blur(8px); display: flex; align-items: center; gap: 6px;
    transition: all 0.15s ease;
  }
  .vr-nav-btn:hover { border-color: var(--gold); background: rgba(30, 41, 59, 0.95); }
  .vr-nav-btn.primary { background: var(--gold); color: #000; border-color: var(--gold); }

  /* 3D SeatMapVR Style Floating Hotspots */
  .vr-hotspot {
    position: absolute; transform: translate(-50%, -50%);
    background: rgba(15, 23, 42, 0.92); border: 1.5px solid var(--gold-light);
    color: #fff; padding: 6px 12px; border-radius: 999px; font-size: 11.5px; font-weight: 800;
    cursor: pointer; backdrop-filter: blur(8px); box-shadow: 0 4px 20px rgba(0,0,0,0.6);
    pointer-events: auto; transition: transform 0.2s ease, background 0.2s ease;
    display: flex; align-items: center; gap: 6px;
  }
  .vr-hotspot:hover { transform: translate(-50%, -50%) scale(1.1); background: var(--gold-light); color: #000; }

  /* Hotspot Detail Popup Modal */
  #amenity-modal {
    position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%); z-index: 120;
    width: min(340px, 90vw); background: rgba(17, 24, 39, 0.96);
    border: 1.5px solid var(--gold); border-radius: 16px; padding: 18px;
    backdrop-filter: blur(16px); box-shadow: 0 20px 48px rgba(0,0,0,0.8);
    display: none; flex-direction: column; gap: 10px;
  }

  /* =========================================================================
     Home Directory View (SeatMaps.com + AeroLOPA Benchmark Structure)
     ========================================================================= */
  .nav-tabs { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
  .nav-tab-btn {
    padding: 7px 13px; border-radius: 999px; font-size: 12.5px; font-weight: 800;
    background: transparent; border: 1px solid transparent; color: #CBD5E1;
    cursor: pointer; text-decoration: none; display: inline-flex; align-items: center; gap: 5px;
    transition: all 0.15s ease;
  }
  .nav-tab-btn:hover { color: #FFF; background: rgba(30, 41, 59, 0.7); }
  .nav-tab-btn.active {
    background: rgba(56, 189, 248, 0.18); border-color: rgba(56, 189, 248, 0.55); color: #38BDF8;
  }

  #home-view {
    height: calc(100% - 60px); overflow-y: auto; background: var(--bg-main);
    padding: 32px 24px 64px;
  }
  .home-container { max-width: 1280px; margin: 0 auto; display: flex; flex-direction: column; gap: 28px; }
  .home-hero {
    background: radial-gradient(circle at 80% 20%, rgba(56, 189, 248, 0.16) 0%, rgba(15, 23, 42, 0.92) 55%, #070D1A 100%);
    border: 1.5px solid var(--border-glow); border-radius: 22px; padding: 36px 32px;
    display: flex; flex-direction: column; gap: 16px; box-shadow: 0 16px 44px rgba(0, 0, 0, 0.45);
  }
  .home-hero h1 { margin: 0; font-size: clamp(24px, 3.2vw, 34px); font-weight: 900; letter-spacing: -0.5px; color: #FFF; }
  .home-hero p { margin: 0; font-size: 15px; color: #CBD5E1; max-width: 780px; line-height: 1.6; }
  .home-search-wrap {
    display: flex; gap: 10px; flex-wrap: wrap; align-items: center; margin-top: 4px;
  }
  .home-search-input {
    flex: 1; min-width: 260px; padding: 13px 18px; border-radius: 14px;
    border: 1.5px solid rgba(56, 189, 248, 0.45); background: rgba(5, 11, 20, 0.9);
    color: #FFF; font-size: 14.5px; font-weight: 700; outline: none;
  }
  .home-search-input:focus { border-color: #38BDF8; box-shadow: 0 0 16px rgba(56, 189, 248, 0.35); }
  .home-tabs { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; justify-content: space-between; }
  .airline-grid {
    display: grid; grid-template-columns: repeat(auto-fill, minmax(340px, 1fr)); gap: 16px;
  }
  .airline-card {
    background: var(--bg-card); border: 1.5px solid var(--border); border-radius: 16px;
    padding: 18px 20px; cursor: pointer; display: flex; flex-direction: column; gap: 12px;
    transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1);
  }
  .airline-card:hover {
    transform: translateY(-3px); border-color: var(--cyan);
    box-shadow: 0 12px 28px rgba(56, 189, 248, 0.22);
  }
  .iata-badge {
    width: 42px; height: 42px; border-radius: 12px; font-weight: 900; font-size: 15px;
    display: flex; align-items: center; justify-content: center; color: #FFF;
    background: linear-gradient(135deg, #1E3A8A, #0284C7); border: 1px solid rgba(255,255,255,0.25);
    flex-shrink: 0;
  }

  #explorer-view { display: none; height: calc(100% - 60px); flex-direction: column; }
  #explorer-view.active { display: flex; }
  #explorer-view .split-container { height: calc(100% - 44px); }
  .explorer-breadcrumb {
    height: 44px; padding: 0 18px; background: rgba(7, 13, 25, 0.96);
    border-bottom: 1px solid var(--border);
    display: flex; align-items: center; justify-content: space-between; gap: 12px;
  }
  .variant-dots { display: flex; align-items: center; gap: 6px; }
  .variant-dot {
    padding: 3px 10px; border-radius: 999px; font-size: 11px; font-weight: 800;
    background: rgba(30, 41, 59, 0.8); border: 1px solid var(--border); color: #CBD5E1; cursor: pointer;
  }
  .variant-dot.active { background: var(--gold); border-color: #FDE047; color: #000; }
</style>
</head>
<body>

<!-- Header -->
<div class="header-bar">
  <div style="display:flex; align-items:center; gap:16px; flex-wrap:wrap;">
    <div class="brand-logo" style="cursor:pointer;" onclick="showHomeView()">
      <span style="font-size:22px">✈️</span>
      <span style="font-weight:900; letter-spacing:-0.4px;">AIR-SEAT</span>
      <span class="version-tag">V2.4 OFFICIAL</span>
    </div>
    <nav class="nav-tabs">
      <button type="button" id="nav-home" class="nav-tab-btn active" onclick="showHomeView()">🏠 항공사 디렉토리</button>
      <button type="button" id="nav-explorer" class="nav-tab-btn" onclick="showExplorerView()">🪑 좌석배치도</button>
      <a href="/walkthrough" class="nav-tab-btn" target="_blank">🚶 3D 아바타 탐험</a>
      <a href="/ar" class="nav-tab-btn" target="_blank">📱 AR 실측</a>
      <a href="/simulator" class="nav-tab-btn" target="_blank">🚀 1인칭 시뮬레이터</a>
    </nav>
  </div>
  <div class="header-actions">
    <select class="ac-selector" id="ac-select" onchange="onAircraftChange()" style="max-width:290px;">
      <option value="KE_B77W">대한항공 (KE) · Boeing 777-300ER (277석)</option>
      <option value="KE_B78X">대한항공 (KE) · Boeing 787-10 (325석)</option>
      <option value="OZ_A388">아시아나항공 (OZ) · Airbus A380-800 (495석)</option>
      <option value="7C_B738">제주항공 (7C) · Boeing 737-800 (189석)</option>
      <option value="TW_A333">티웨이항공 (TW) · Airbus A330-300 (347석)</option>
      <option value="LJ_B772">진에어 (LJ) · Boeing 777-200ER (393석)</option>
      <option value="AA_B77W">아메리칸 항공 (AA) · Boeing 777-300ER (304석)</option>
      <option value="QR_B77W">카타르 항공 (QR) · B777-300ER Qsuite (354석)</option>
      <option value="EY_B789">에티하드 항공 (EY) · B787-9 Studio (299석)</option>
      <option value="EK_A388">에미레이트 항공 (EK) · A380-800 (517석)</option>
      <option value="SQ_A359">싱가포르 항공 (SQ) · A350-900 (253석)</option>
      <option value="DL_A359">델타 항공 (DL) · A350-900 델타원 (306석)</option>
      <option value="A3_A20N">에게안 항공 (A3) · A320neo (180석)</option>
      <option value="SK_A320">스칸디나비아 항공 (SAS) · A320 (168석)</option>
    </select>
    <button class="btn-pill" onclick="searchGoogleCurrentPlane()">🔍 실사 리뷰</button>
    <button class="btn-pill gold" onclick="openVrForFirstSeat()">🌐 360° VR</button>
  </div>
</div>

<!-- =========================================================================
     VIEW 1: HOME DIRECTORY (SeatMaps.com + AeroLOPA 스타일 메인 포털)
     ========================================================================= -->
<div id="home-view">
  <div class="home-container">
    <section class="home-hero">
      <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
        <span class="version-tag" style="margin-left:0;">SEATMAPS · AEROLOPA BENCHMARK</span>
        <span style="font-size:12px; color:#38BDF8; font-weight:800;">14개 기종 · 3D 아바타 탐험 · AR 실측 지원</span>
      </div>
      <h1>글로벌 항공사 좌석배치도 &amp; 3D/AR 기내 실측</h1>
      <p>
        항공사, 기종 또는 항공편명(예: <b style="color:#FFF;">KE081, 대한항공, Qsuite, 제주항공, B777</b>)을 검색해 정확한 좌석 피치, 창문 정렬, 비상구 위치와 3D·AR 실측 시야를 바로 확인하세요.
      </p>
      <div class="home-search-wrap">
        <input id="home-search-input" class="home-search-input" type="text" placeholder="항공사 · 기종 · 편명 검색 (예: 대한항공, KE081, A380, Qsuite, 7C)..." oninput="filterHomeCards()" />
        <button type="button" class="btn-pill gold" style="padding:12px 20px; font-size:13.5px;" onclick="jumpFirstMatchedAircraft()">좌석도 바로 열기 ▶</button>
      </div>
      <div style="display:flex; gap:8px; flex-wrap:wrap; align-items:center; margin-top:4px;">
        <span style="font-size:11.5px; color:#94A3B8; font-weight:800;">인기 편명:</span>
        <button type="button" class="filter-chip" onclick="openAircraftFromHome('KE_B77W')">✈️ KE081 인천→뉴욕 (B777-300ER)</button>
        <button type="button" class="filter-chip" onclick="openAircraftFromHome('KE_B78X')">✈️ KE703 인천→도쿄 (B787-10)</button>
        <button type="button" class="filter-chip" onclick="openAircraftFromHome('QR_B77W')">✈️ QR859 인천→도하 (Qsuite)</button>
        <button type="button" class="filter-chip" onclick="openAircraftFromHome('7C_B738')">✈️ 7C101 김포→제주 (B737-800)</button>
        <button type="button" class="filter-chip" onclick="openAircraftFromHome('A3_A20N')">✈️ A3601 아테네→런던 (A320neo)</button>
      </div>
    </section>

    <div class="home-tabs">
      <div style="display:flex; gap:8px; flex-wrap:wrap;">
        <button type="button" class="filter-chip active" data-cat="all" onclick="setHomeCategory('all')">전체 기종 (14)</button>
        <button type="button" class="filter-chip" data-cat="kr" onclick="setHomeCategory('kr')">🇰🇷 국적기 &amp; 국내 LCC (6)</button>
        <button type="button" class="filter-chip" data-cat="global" onclick="setHomeCategory('global')">🌍 글로벌 대형기 (6)</button>
        <button type="button" class="filter-chip" data-cat="eu" onclick="setHomeCategory('eu')">🇪🇺 유럽 단거리 (2)</button>
      </div>
      <div style="display:flex; gap:8px; flex-wrap:wrap;">
        <a href="/walkthrough" target="_blank" class="btn-pill" style="background:rgba(16,185,129,0.2); border-color:#34D399;">🚶 KE B777-300ER 3D 아바타 탐험 ↗</a>
        <a href="/ar" target="_blank" class="btn-pill" style="background:rgba(139,92,246,0.2); border-color:#A78BFA;">📱 AR 증강현실 실측 ↗</a>
      </div>
    </div>

    <div class="airline-grid" id="airline-cards-grid"></div>

    <footer style="border-top:1px solid var(--border); padding-top:18px; display:flex; justify-content:space-between; flex-wrap:wrap; gap:12px; font-size:12px; color:#94A3B8;">
      <span><b>AIR-SEAT V2.4</b> · AeroLOPA &amp; SeatMaps 공시 제원 기반 좌석 탐색 · 3D 아바타 · AR 실측 플랫폼</span>
      <span><a href="/walkthrough" target="_blank" style="color:#38BDF8; text-decoration:none;">3D 탐험</a> · <a href="/ar" target="_blank" style="color:#38BDF8; text-decoration:none;">AR 실측</a> · <a href="/simulator" target="_blank" style="color:#38BDF8; text-decoration:none;">1인칭 시뮬레이터</a></span>
    </footer>
  </div>
</div>

<!-- =========================================================================
     VIEW 2: SEAT MAP EXPLORER (기존 2분할 상세 좌석배치도 워크스페이스)
     ========================================================================= -->
<div id="explorer-view">
  <div class="explorer-breadcrumb">
    <div style="display:flex; align-items:center; gap:10px;">
      <button type="button" class="btn-pill" style="padding:4px 12px; font-size:11.5px;" onclick="showHomeView()">← 항공사 목록 (Home)</button>
      <span id="breadcrumb-ac-name" style="font-size:12.5px; font-weight:800; color:#E2E8F0;">대한항공 · B777-300ER</span>
    </div>
    <div class="variant-dots" id="variant-dots"></div>
  </div>

<!-- Main Split Container -->
<div class="split-container">

  <!-- LEFT: 2D Fuselage Layout -->
  <div class="left-seatmap-pane">
    <div style="padding: 12px 18px; border-bottom: 1.5px solid var(--border); display: flex; justify-content: space-between; align-items: center; font-size: 13.5px; font-weight: 800; color: #FFFFFF; background: rgba(15,23,42,0.85);">
      <span>좌석을 누르면 1인칭 탑승 뷰로 즉시 착석합니다</span>
      <span style="color:var(--gold-light); font-weight:900;">클릭 = 1인칭 3D 탑승</span>
    </div>
    <div class="seatmap-legend-bar" id="seatmap-legend-bar"></div>
    <div class="smart-filter-bar" id="smart-filter-bar">
      <button type="button" class="filter-chip active" data-filter="all" onclick="setSeatFilter('all')">전체</button>
      <button type="button" class="filter-chip" data-filter="best" onclick="setSeatFilter('best')">🟢 명당 추천</button>
      <button type="button" class="filter-chip" data-filter="window" onclick="setSeatFilter('window')">🪟 창가석</button>
      <button type="button" class="filter-chip" data-filter="aisle" onclick="setSeatFilter('aisle')">🚶 통로석</button>
      <button type="button" class="filter-chip" data-filter="exit" onclick="setSeatFilter('exit')">🚪 비상구</button>
      <button type="button" class="filter-chip" id="btn-compare-mode" onclick="toggleCompareMode()">⚖️ 비교 (0/3)</button>
    </div>

    <div class="seatmap-scroll-area" id="seatmap-scroll">
      <div class="nose-cone">
        <div class="cockpit-windows">
          <div class="cockpit-win"></div>
          <div class="cockpit-win center"></div>
          <div class="cockpit-win center"></div>
          <div class="cockpit-win"></div>
        </div>
        <div class="nose-title">▲ NOSE · COCKPIT 조종실 방향 ▲</div>
      </div>
      <div id="seat-rows-container" style="display:flex; flex-direction:column; align-items:center;"></div>
      <div class="tail-cone">▼ TAIL · REAR GALLEY 후방 갤리 방향 ▼</div>
    </div>
  </div>

  <!-- RIGHT: SeatMaps.com Style Information Panel -->
  <div class="right-info-pane">
    <div class="ac-headline">
      <div>
        <h1 class="ac-title" id="plane-title">에게안 항공 (Aegean Airlines) · Airbus A320neo (180석)</h1>
        <div class="ac-subtitle" id="plane-sub">Business (유러피언 비즈니스) · Economy (이코노미)</div>
      </div>
      <div class="total-seats-badge" id="plane-total-badge">총 180석</div>
    </div>

    <!-- Capacity Bar -->
    <div>
      <div class="capacity-bar" id="cap-bar"></div>
      <div class="cap-labels" id="cap-labels"></div>
    </div>

    <!-- 좌석 나란히 비교 드로어 (최대 3개 좌석 비교) -->
    <div class="compare-drawer" id="compare-drawer">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
        <span style="font-size:15px; font-weight:900; color:#FFF;">⚖️ 선택한 좌석 나란히 비교 (<span id="compare-count-lbl">0</span>/3)</span>
        <button class="btn-pill" style="font-size:11px;" onclick="clearCompareSeats()">초기화 ✕</button>
      </div>
      <div class="compare-grid" id="compare-grid"></div>
    </div>

    <!-- Sunny Side™ 노선별 태양광 · 눈부심 도우미 -->
    <div class="specs-card" style="padding:18px 22px;">
      <div class="specs-card-title" style="margin-bottom:10px;">
        <span>☀️ Sunny Side™ 노선별 햇빛 방향 & 창가석 추천</span>
        <span style="font-size:11px; color:var(--text-muted);">AeroLOPA 방식 일조량 가이드</span>
      </div>
      <div style="display:flex; gap:10px; flex-wrap:wrap; align-items:center;">
        <select id="sunny-dir" class="ac-selector" style="padding:6px 12px; font-size:12.5px;" onchange="updateSunnySide()">
          <option value="east">동향 비행 (인천 → 미주 · 일본)</option>
          <option value="west">서향 비행 (인천 → 유럽 · 중동)</option>
          <option value="south">남향 비행 (인천 → 동남아 · 대양주)</option>
        </select>
        <select id="sunny-time" class="ac-selector" style="padding:6px 12px; font-size:12.5px;" onchange="updateSunnySide()">
          <option value="am">오전 / 정오 출발</option>
          <option value="pm">오후 / 노을 비행</option>
        </select>
        <div id="sunny-result" style="flex:1; min-width:240px; font-size:13px; color:#E2E8F0; background:#0F172A; padding:8px 14px; border-radius:10px; border:1px solid var(--border);"></div>
      </div>
    </div>

    <!-- Cabin Specs Table (SeatMaps.com 스타일) -->
    <div class="specs-card">
      <div class="specs-card-title">
        <span>클래스별 좌석 제원 & 사양 비교 (Seat Specifications)</span>
        <span style="font-size:11px; color:var(--text-muted);">AeroLOPA & SeatMaps 공시 제원</span>
      </div>
      <div id="cabin-amenity-bar" style="display:flex; flex-wrap:wrap; gap:8px; margin-bottom:12px;"></div>
      <table class="specs-table">
        <thead>
          <tr>
            <th>클래스 (Class)</th>
            <th>좌석수</th>
            <th>피치 (Pitch)</th>
            <th>너비 (Width)</th>
            <th>기울기 (Recline)</th>
            <th>시트 플랫폼 / 특징</th>
          </tr>
        </thead>
        <tbody id="specs-tbody"></tbody>
      </table>
    </div>

    <!-- Gallery & Amenities -->
    <div class="specs-card">
      <div class="specs-card-title">
        <span>실제 객실 사진 & 360° VR 레퍼런스 (3DSeatMapVR)</span>
        <button class="btn-pill" style="font-size:11px;" onclick="searchGoogleCurrentPlane()">구글 이미지 더보기 ↗</button>
      </div>
      <div class="gallery-grid" id="gallery-grid"></div>
    </div>

    <!-- 인기 항공기의 3D 객실 뷰 (SeatMaps.com 8대 대표 컬렉션) -->
    <div class="specs-card" style="border:1.5px solid var(--border-glow); background: linear-gradient(180deg, rgba(15,23,42,0.95) 0%, rgba(10,19,36,0.98) 100%);">
      <div class="specs-card-title">
        <div style="display:flex; align-items:center; gap:8px;">
          <span style="font-size:20px;">🌐</span>
          <span style="font-size:17px; font-weight:900; color:#FFFFFF;">인기 항공기의 3D 객실 뷰</span>
          <span class="version-tag" style="background:#2563EB; color:#FFF; box-shadow:0 0 10px rgba(37,99,235,0.5);">360° VR & 3D 영상</span>
        </div>
        <button class="btn-pill gold" onclick="openPopular3D('lufthansa', true)">▶ 3D 영상 자동재생 투어</button>
      </div>
      <div style="font-size:12.5px; color:#94A3B8; margin-bottom:12px;">
        SeatMaps.com 공시 8대 글로벌 항공사 객실 360° 파노라마 뷰 및 3D 시네마틱 회전 영상
      </div>
      <div class="popular-3d-grid" id="popular-3d-grid"></div>
    </div>

    <!-- Cabin Amenities Summary -->
    <div class="specs-card">
      <div class="specs-card-title">
        <span>기내 편의 시설 & 서비스 (In-flight Amenities)</span>
      </div>
      <div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap:14px; font-size:13.5px;">
        <div style="background:#111827; padding:14px; border-radius:10px; border:1.5px solid var(--border);">
          <div style="font-weight:900; color:var(--cyan); margin-bottom:6px; font-size:15px;">⚡ 전원 & 충전</div>
          <div style="color:#F1F5F9; line-height:1.6;">전 좌석 110V AC 유니버설 콘센트 및 60W 고속 USB-C/A 포트 구비</div>
        </div>
        <div style="background:#111827; padding:14px; border-radius:10px; border:1.5px solid var(--border);">
          <div style="font-weight:900; color:var(--gold-light); margin-bottom:6px; font-size:15px;">📶 기내 Wi-Fi</div>
          <div style="color:#F1F5F9; line-height:1.6;">Panasonic / Viasat 고속 위성 Wi-Fi 서비스 (메시징 및 웹서핑)</div>
        </div>
        <div style="background:#111827; padding:14px; border-radius:10px; border:1.5px solid var(--border);">
          <div style="font-weight:900; color:#C084FC; margin-bottom:6px; font-size:15px;">📺 개인 모니터 (IFE)</div>
          <div style="color:#F1F5F9; line-height:1.6;">퍼스트 17", 비즈니스 15.4", 이코노미 10.2" 터치스크린 및 블루투스 오디오</div>
        </div>
        <div style="background:#111827; padding:14px; border-radius:10px; border:1.5px solid var(--border);">
          <div style="font-weight:900; color:#34D399; margin-bottom:6px; font-size:15px;">🍽️ 기내식 & 스낵 바</div>
          <div style="color:#F1F5F9; line-height:1.6;">장거리 셰프 코스 요리, 무료 와인 및 비즈니스 워크업 셀프 스낵 바</div>
        </div>
      </div>
    </div>
  </div>

</div>
</div><!-- /#explorer-view -->


<!-- =========================================================================
     3DSeatMapVR (Etihad Style) 1인칭 탑승자 360° 가상 뷰 오버레이
     ========================================================================= -->
<div id="vr-overlay">
  <!-- 3D WebGL Canvas Container (360° 파노라마 전용) -->
  <div id="vr-canvas-container"></div>
  <!-- 16:9 고화질 단면 실사 뷰어 (왜곡 방지용 듀얼 모드) -->
  <div id="vr-flat-stage" style="display:none; position:absolute; inset:0; background:radial-gradient(circle at center, #0F172A 0%, #020617 100%); align-items:center; justify-content:center; padding:82px 24px 86px;">
    <img id="vr-flat-img" src="" alt="객실 실사" style="max-width:100%; max-height:100%; border-radius:16px; box-shadow:0 24px 64px rgba(0,0,0,0.85); border:1.5px solid rgba(56,189,248,0.35); object-fit:contain; transition:filter 0.25s ease;" />
  </div>

  <!-- Top Info Bar in VR -->
  <div class="vr-top-bar">
    <div style="display:flex; align-items:center; gap:10px; flex-wrap:wrap;">
      <button class="vr-back-btn" onclick="closeVrOverlay()" title="2D 좌석 배치도로 복귀">
        <span style="font-size:15px">←</span> <b>2D 배치도로 복귀 (Back)</b>
      </button>
      <span class="version-tag">V1.8 OFFICIAL</span>
      <div class="vr-seat-pill" id="vr-seat-badge">
        <span style="font-size:16px">💺</span>
        <span id="vr-seat-code">BUSINESS 2A</span>
        <span style="color:#9CA3AF; font-size:12px;" id="vr-seat-class">플래그십 비즈니스 스위트</span>
      </div>
    </div>
    <div style="display:flex; gap:8px; align-items:center;">
      <button class="vr-nav-btn primary" onclick="toggleAutoRotate()" id="btn-vr-autorotate" title="360도 카메라가 부드럽게 자동 회전하며 3D 영상처럼 감상합니다">
        <span id="ar-icon">▶</span> <b id="ar-text">3D 영상 자동회전</b>
      </button>
      <button class="vr-nav-btn" onclick="toggleVrNightMood()" id="btn-vr-night" title="주간/야간 객실 무드 조명을 전환합니다">
        🌙 야간 무드
      </button>
      <a id="vr-sim-direct-btn" href="/simulator" target="_blank" class="vr-nav-btn" style="text-decoration:none; display:inline-flex; align-items:center; gap:6px; background:linear-gradient(135deg,#2563EB,#1D4ED8); border:1.5px solid #60A5FA; box-shadow:0 0 12px rgba(37,99,235,0.4); font-weight:800;">
        🚀 1인칭 탑승 시뮬레이터 ▶
      </a>
      <div style="position:relative; display:inline-block;">
        <button class="vr-nav-btn" onclick="toggleZoneMenu()">🌐 360° 실사 둘러보기 ▾</button>
        <div id="vr-zone-menu" class="zone-menu-popup">
          <div onclick="switchVrZone('biz')">💼 비즈니스 클래스 (전방 360°)</div>
          <div onclick="switchVrZone('aft')">💺 메인 캐빈 / 이코노미 (후방 360°)</div>
          <div onclick="switchVrZone('fwd')">🛫 전방 엔트리 & 메인 도어 360°</div>
          <div onclick="switchVrZone('galley')">☕ 비상구 & 승무원 갤리 360°</div>
          <div onclick="switchVrZone('lav')">🚻 기내 화장실 내부 360°</div>
        </div>
      </div>
      <button class="vr-nav-btn" onclick="toggleAmenitiesHotspots()" id="btn-amenity-toggle">🏷️ 편의시설 핫스팟 ON</button>
      <button class="vr-close-btn" onclick="closeVrOverlay()" title="2D 배치도로 복귀">✕</button>
    </div>
  </div>

  <!-- 3D Hotspot Elements Container (SeatMaps 30E 스타일 뱃지 및 아이콘) -->
  <div id="vr-hotspots-layer" style="position:absolute; inset:0; pointer-events:none; z-index:105;">
    <!-- Seat Central Tag (스크린샷 재현) -->
    <div class="vr-hotspot" id="hotspot-center-tag" style="left:50%; top:50%;">
      <span id="hs-seat-label" style="font-weight:900;">BUSINESS 2A</span>
      <span style="background:var(--gold); color:#000; padding:1px 6px; border-radius:4px; font-size:9.5px;">선택됨</span>
    </div>

    <!-- Power Outlet Tag -->
    <div class="vr-hotspot" id="hs-power" style="left:38%; top:65%;" onclick="openAmenityDetail('power')">
      <span>⚡ 전원/USB</span>
    </div>

    <!-- Tray / Cup Tag -->
    <div class="vr-hotspot" id="hs-tray" style="left:50%; top:72%;" onclick="openAmenityDetail('tray')">
      <span>🥤 컵홀더 & 트레이</span>
    </div>

    <!-- Window Tag -->
    <div class="vr-hotspot" id="hs-window" style="left:82%; top:45%;" onclick="openAmenityDetail('window')">
      <span>🪟 창문 정면 뷰</span>
    </div>

    <!-- Legroom Tag -->
    <div class="vr-hotspot" id="hs-legroom" style="left:50%; top:86%;" onclick="openAmenityDetail('legroom')">
      <span id="hs-legroom-lbl">📐 레그룸 확인</span>
    </div>
  </div>

  <!-- Amenity Detail Modal Popup -->
  <div id="amenity-modal">
    <div style="display:flex; justify-content:space-between; align-items:center;">
      <b style="color:var(--gold-light); font-size:14px;" id="amenity-modal-title">좌석 상세 사양</b>
      <button style="background:none; border:none; color:#9CA3AF; cursor:pointer; font-size:16px;" onclick="closeAmenityDetail()">✕</button>
    </div>
    <div style="font-size:12px; color:#D1D5DB; line-height:1.5;" id="amenity-modal-body"></div>
    <button class="btn-pill gold" style="width:100%; justify-content:center; margin-top:4px;" onclick="searchGoogleAmenity()">구글 이미지로 실제 모습 보기 ↗</button>
  </div>

  <!-- Bottom Navigation & 1인칭 인터랙션 컨트롤러 in VR -->
  <div class="vr-bottom-bar">
    <button class="vr-nav-btn" onclick="navigateSeat(-1)">‹ 이전 좌석 (<span id="prev-seat-lbl">1D</span>)</button>
    <button class="vr-nav-btn primary" onclick="setVrCameraAngle('front')">👀 정면 뷰</button>
    <button class="vr-nav-btn" onclick="setVrCameraAngle('window')">🪟 옆 창문·하늘 뷰</button>
    <button class="vr-nav-btn" onclick="setVrCameraAngle('legroom')">📐 무릎 레그룸 뷰</button>
    <button class="vr-nav-btn" onclick="setVrCameraAngle('bed')">💡 천장·오버헤드 뷰</button>
    <button class="vr-nav-btn" onclick="navigateSeat(1)">다음 좌석 (<span id="next-seat-lbl">2B</span>) ›</button>
  </div>
</div>

<!-- 고해상도 16:9 실사 라이트박스 모달 -->
<div id="photo-lightbox" onclick="if(event.target===this) closePhotoLightbox()">
  <div class="lightbox-card">
    <div style="padding:14px 20px; border-bottom:1px solid var(--border); display:flex; justify-content:space-between; align-items:center; gap:12px;">
      <div style="display:flex; align-items:center; gap:10px;">
        <span id="lb-badge" class="version-tag" style="margin-left:0;">CLASS</span>
        <b id="lb-title" style="color:#FFF; font-size:15px;">객실 실사 뷰</b>
      </div>
      <div style="display:flex; align-items:center; gap:8px;">
        <button class="btn-pill gold" onclick="switchLightboxToVr()">🌐 360° VR 파노라마로 보기 ▶</button>
        <button class="vr-close-btn" style="width:34px; height:34px; font-size:15px;" onclick="closePhotoLightbox()">✕</button>
      </div>
    </div>
    <img id="lb-img" class="lightbox-img" src="" alt="객실 실사">
  </div>
</div>


<script>
// =========================================================================
// Global Aircraft Data (SeatMaps.com 레퍼런스 데이터)
// =========================================================================
const FLEET_DATA = {
  A3_A20N: {
    id: 'A3_A20N',
    airline: '에게안 항공 (Aegean Airlines)',
    aircraft: 'Airbus A320neo (180석 유러피언 비즈니스 테이블)',
    total: 180,
    classes: [
      { name: 'Business (유러피언 비즈니스)', key: 'business', color: '#1E3A8A', count: 12, pitch: '84 cm (33")', width: '46 cm (18")', recline: '10 cm (4")', platform: '중간석 블록 · 전용 중앙 칵테일 테이블 장착 (실사 확인)' },
      { name: 'Economy (이코노미)', key: 'eco', color: '#1F2937', count: 168, pitch: '76~79 cm (30~31")', width: '46 cm (18")', recline: '8 cm (3")', platform: 'Collins Meridian 인체공학 슬림라인 시트 · USB 포트' }
    ],
    gallery: [
      { badge: 'BUSINESS', title: '에게안 비즈니스 중간석 테이블 실사', url: '/static/seat_refs/aegean_a320neo_real.jpg' },
      { badge: 'ECONOMY', title: '에게안 A320neo 이코노미 3-3', url: '/static/seat_refs/a3_a20n_economy.jpg' },
      { badge: 'CABIN', title: '전방 도어 & 갤리 360°', url: '/static/seat_refs/fwd_entry_360.jpg' }
    ],
    rows: [
      { type: 'cabin_header', label: 'BUSINESS CLASS (중간석 테이블 트레이 장착) · 12석' },
      { row: 1, classKey: 'business', isExit: true, layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 2, classKey: 'business', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 3, classKey: 'business', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { type: 'divider', label: 'MOVABLE CURTAIN (유동형 커튼 분리선)' },
      { type: 'cabin_header', label: 'ECONOMY CLASS (3-3 슬림라인) · 168석' },
      { row: 4, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 5, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 6, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 7, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 8, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 9, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 10, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { type: 'wing_start', label: 'MAIN WING FRONT (주날개 전방)' },
      { row: 11, classKey: 'eco', isExit: true, layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 12, classKey: 'eco', isExit: true, layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 14, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 15, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 16, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 17, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 18, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 19, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 20, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { type: 'wing_end', label: 'MAIN WING REAR (주날개 후방 끝)' },
      { row: 21, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 22, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 23, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 24, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 25, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 26, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 27, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 28, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 29, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 30, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 31, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { type: 'divider', label: 'REAR LAVATORIES & GALLEY' }
    ]
  },
  SK_A320: {
    id: 'SK_A320',
    airline: '스칸디나비아 항공 (SAS)',
    aircraft: 'Airbus A320-200 (168석 SeatMaps 공시)',
    total: 168,
    classes: [
      { name: 'SAS Plus (프리미엄)', key: 'peco', color: '#581C87', count: 30, pitch: '79~81 cm (31~32")', width: '46 cm (18")', recline: '8 cm (3")', platform: '패스트트랙 · 라운지 무료 · 무료 기내식 식음료' },
      { name: 'SAS Go (이코노미)', key: 'eco', color: '#1F2937', count: 138, pitch: '76 cm (30")', width: '46 cm (18")', recline: '5 cm (2")', platform: '3-3 유러피언 좌석 · USB 충전기 장착' }
    ],
    gallery: [
      { badge: 'SAS PLUS / GO', title: 'SAS A320 북유럽 미니멀 객실', url: '/static/seat_refs/sk_a320_cabin.jpg' },
      { badge: 'CABIN', title: '전방 도어 & 엔트리 360°', url: '/static/seat_refs/fwd_entry_360.jpg' },
      { badge: 'GALLEY', title: 'A320 갤리 & 비상구', url: '/static/seat_refs/galley_360.jpg' }
    ],
    rows: [
      { type: 'cabin_header', label: 'SAS PLUS (프리미엄 이코노미) · 30석' },
      { row: 1, classKey: 'peco', isExit: true, layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 2, classKey: 'peco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 3, classKey: 'peco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 4, classKey: 'peco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 5, classKey: 'peco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { type: 'divider', label: 'CURTAIN DIVIDER (커튼 분리선)' },
      { type: 'cabin_header', label: 'SAS GO (이코노미) · 138석' },
      { row: 6, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 7, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 8, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { type: 'wing_start', label: 'MAIN WING FRONT (주날개 전방)' },
      { row: 9, classKey: 'eco', isExit: true, layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 10, classKey: 'eco', isExit: true, layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 11, classKey: 'eco', missingWin: ['A', 'F'], layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 12, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 14, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 15, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 16, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 17, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 18, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 19, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 20, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { type: 'wing_end', label: 'MAIN WING REAR (주날개 후방 끝)' },
      { row: 21, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 22, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 23, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 24, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 25, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 26, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 27, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 28, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 29, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { type: 'divider', label: 'REAR LAVATORIES & GALLEY' }
    ]
  },
  AA_B77W: {
    id: 'AA_B77W',
    airline: '아메리칸 항공 (American Airlines)',
    aircraft: 'Boeing 777-300ER (77W)',
    total: 304,
    classes: [
      { name: 'Flagship First', key: 'first', color: '#831843', count: 8, pitch: '163 cm (64")', width: '55 cm (21.5")', recline: '180° 풀플랫', platform: 'Safran Flagship Suite 침대 전환 회전 시트' },
      { name: 'Flagship Business', key: 'business', color: '#1E3A8A', count: 52, pitch: '152~155 cm (60~61")', width: '52 cm (20.5")', recline: '180° 풀플랫', platform: 'Safran Cirrus 1-2-1 전석 통로 직결 역헤링본' },
      { name: 'Premium Economy', key: 'peco', color: '#581C87', count: 28, pitch: '97 cm (38")', width: '48 cm (19")', recline: '15 cm (6")', platform: 'Collins MiQ 2-4-2 가죽 레그레스트 시트' },
      { name: 'Main Cabin Extra', key: 'mextra', color: '#065F46', count: 28, pitch: '91 cm (36")', width: '43~44 cm (17.5")', recline: '12 cm (5")', platform: '추가 레그룸 3-4-3 전용 오버헤드 빈' },
      { name: 'Main Cabin', key: 'eco', color: '#1F2937', count: 188, pitch: '79~81 cm (31~32")', width: '43 cm (17.1")', recline: '10 cm (4")', platform: '3-4-3 고밀도 배열 터치 IFE 스크린' },
    ],
    gallery: [
      { badge: 'FIRST / BIZ', title: 'Flagship First & Business 1-2-1', url: '/static/seat_refs/biz_360.jpg' },
      { badge: 'PREMIUM', title: 'Premium Economy 2-4-2', url: '/static/seat_refs/widebody_peco_cabin.jpg' },
      { badge: 'ECONOMY', title: 'Main Cabin 3-4-3 360°', url: '/static/seat_refs/aft_cabin_360.jpg' },
      { badge: 'LOPA', title: 'B777 도면 (LOPA)', url: '/static/seat_refs/b777_seatmap.png' },
    ],
    // Rows Definition
    rows: [
      { type: 'cabin_header', label: 'FLAGSHIP FIRST CLASS (1-2-1) · 8석' },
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
      { type: 'divider', label: 'REAR GALLEY & LAVATORIES' }
    ]
  },
  KE_B77W: {
    id: 'KE_B77W',
    airline: '대한항공 (Korean Air)',
    aircraft: 'Boeing 777-300ER (277석)',
    total: 277,
    classes: [
      { name: 'First (코스모 스위트 2.0)', key: 'first', color: '#831843', count: 8, pitch: '211 cm (83")', width: '61 cm (24")', recline: '180° 풀플랫', platform: '완전 독립 슬라이딩 도어 스위트' },
      { name: 'Prestige (프레스티지 스위트)', key: 'business', color: '#1E3A8A', count: 42, pitch: '190 cm (75")', width: '53 cm (21")', recline: '180° 풀플랫', platform: 'Collins Apex 전석 통로 직결 배치' },
      { name: 'Economy (뉴 이코노미)', key: 'eco', color: '#1F2937', count: 227, pitch: '84~86 cm (33~34")', width: '46 cm (18.1")', recline: '118°', platform: '3-3-3 동급 최대 여유 피치 배열' },
    ],
    gallery: [
      { badge: 'FIRST', title: '코스모 스위트 2.0 (퍼스트)', url: '/static/seat_refs/ke_first_kosmo.jpg' },
      { badge: 'PRESTIGE', title: '프레스티지 스위트 2.0 (비즈니스)', url: '/static/seat_refs/ke_prestige_20.jpg' },
      { badge: 'ECONOMY', title: '대한항공 뉴 이코노미 3-3-3', url: '/static/seat_refs/ke_economy_cabin.jpg' },
      { badge: 'LOPA', title: 'B777 배치 도면', url: '/static/seat_refs/b777_seatmap.png' },
    ],
    rows: [
      { type: 'cabin_header', label: 'KOSMO SUITE 2.0 FIRST (1-2-1) · 8석' },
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
      { type: 'divider', label: 'REAR GALLEY & LAVATORIES' }
    ]
  },
  EY_B789: {
    id: 'EY_B789',
    airline: '에티하드 항공 (Etihad Airways)',
    aircraft: 'Boeing 787-9 Dreamliner (299석)',
    total: 299,
    classes: [
      { name: 'Business Studio', key: 'business', color: '#1E3A8A', count: 28, pitch: '185 cm (73")', width: '56 cm (22")', recline: '180° 풀플랫', platform: '3DSeatMapVR 레퍼런스 스튜디오 스위트' },
      { name: 'Economy Smart', key: 'eco', color: '#1F2937', count: 271, pitch: '79~81 cm (31~32")', width: '44 cm (17.2")', recline: '15 cm', platform: '독창적 헤드레스트 스마트 시트' },
    ],
    gallery: [
      { badge: 'BUSINESS', title: 'Etihad Business Studio 1-2-1', url: '/static/seat_refs/ey_b789_studio.jpg' },
      { badge: 'ECONOMY', title: 'Dreamliner Economy Smart 360°', url: '/static/seat_refs/aft_cabin_360.jpg' },
    ],
    rows: [
      { type: 'cabin_header', label: 'BUSINESS STUDIO (1-2-1)' },
      { row: 5, classKey: 'business', layout: ['A', null, 'E', 'F', null, 'K'] },
      { row: 6, classKey: 'business', layout: ['A', null, 'E', 'F', null, 'K'] },
      { row: 7, classKey: 'business', layout: ['A', null, 'E', 'F', null, 'K'] },
      { type: 'divider', label: 'GALLEY & EXIT' },
      { type: 'cabin_header', label: 'ECONOMY SMART SEATS (3-3-3)' },
      { row: 15, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', null, 'H', 'J', 'K'] },
      { row: 16, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', null, 'H', 'J', 'K'] },
    ]
  },
  EK_A388: {
    id: 'EK_A388',
    airline: '에미레이트 항공 (Emirates)',
    aircraft: 'Airbus A380-800 (517석 3클래스)',
    total: 517,
    classes: [
      { name: 'First Class Private Suite', key: 'first', color: '#831843', count: 14, pitch: '218 cm (86")', width: '58 cm (23")', recline: '180° 풀플랫', platform: '샤워 스파 & 프라이빗 도어 골드 스위트' },
      { name: 'Business Class', key: 'business', color: '#1E3A8A', count: 76, pitch: '122 cm (48")', width: '47 cm (18.5")', recline: '180° 풀플랫', platform: '온보드 바 라운지 & 미니바 장착' },
      { name: 'Economy Class', key: 'eco', color: '#1F2937', count: 427, pitch: '81~86 cm (32~34")', width: '45 cm (17.5")', recline: '15 cm', platform: '3-4-3 메인 데크 대형 ice IFE' },
    ],
    gallery: [
      { badge: 'FIRST', title: 'A380 퍼스트 프라이빗 스위트', url: '/static/seat_refs/ek_a380_first.jpg' },
      { badge: 'BUSINESS', title: 'A380 비즈니스 & 라운지 360°', url: '/static/seat_refs/biz_360.jpg' },
      { badge: 'ECONOMY', title: 'A380 메인데크 이코노미', url: '/static/seat_refs/cabin_real_widebody.jpg' },
      { badge: 'LOPA', title: 'A380 도면 (LOPA)', url: '/static/seat_refs/a380_seatmap.png' },
    ],
    rows: [
      { type: 'cabin_header', label: 'UPPER DECK - FIRST CLASS SUITES (1-2-1)' },
      { row: 1, classKey: 'first', layout: ['A', null, 'E', 'F', null, 'K'] },
      { row: 2, classKey: 'first', layout: ['A', null, 'E', 'F', null, 'K'] },
      { type: 'cabin_header', label: 'UPPER DECK - BUSINESS CLASS (1-2-1)' },
      { row: 7, classKey: 'business', layout: ['A', null, 'E', 'F', null, 'K'] },
      { row: 8, classKey: 'business', layout: ['A', null, 'E', 'F', null, 'K'] },
      { type: 'cabin_header', label: 'MAIN DECK - ECONOMY CLASS (3-4-3)' },
      { row: 43, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', 'G', null, 'H', 'J', 'K'] },
      { row: 44, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', 'G', null, 'H', 'J', 'K'] },
    ]
  },
  KE_B78X: {
    id: 'KE_B78X',
    airline: '대한항공 (Korean Air)',
    aircraft: 'Boeing 787-10 Dreamliner (325석 최신도입)',
    total: 325,
    classes: [
      { name: 'Prestige Suites 2.0', key: 'business', color: '#1E3A8A', count: 36, pitch: '198 cm (78")', width: '53 cm (21")', recline: '180° 풀플랫', platform: '도어 장착 프라이빗 스위트 2.0 · 24인치 4K 모니터 · 무선 충전' },
      { name: 'Economy Class', key: 'eco', color: '#1F2937', count: 289, pitch: '81~84 cm (32~33")', width: '44 cm (17.2")', recline: '118°', platform: '3-3-3 드림라이너 초대형 전자식 창문 (28×47cm)' },
    ],
    gallery: [
      { badge: 'PRESTIGE 2.0', title: '프레스티지 2.0 도어 스위트', url: '/static/seat_refs/ke_prestige_20.jpg' },
      { badge: 'ECONOMY', title: 'B787-10 드림라이너 이코노미', url: '/static/seat_refs/ke_economy_cabin.jpg' },
      { badge: 'GALLEY', title: '드림라이너 갤리 & 비상구', url: '/static/seat_refs/galley_360.jpg' },
    ],
    rows: [
      { type: 'cabin_header', label: 'PRESTIGE SUITES 2.0 (1-2-1 SLIDING DOOR)' },
      { row: 7, classKey: 'business', layout: ['A', null, 'D', 'E', null, 'J'] },
      { row: 8, classKey: 'business', layout: ['A', null, 'D', 'E', null, 'J'] },
      { row: 9, classKey: 'business', layout: ['A', null, 'D', 'E', null, 'J'] },
      { row: 10, classKey: 'business', layout: ['A', null, 'D', 'E', null, 'J'] },
      { type: 'wing_start', label: 'MAIN WING / EXIT DOOR 2' },
      { type: 'divider', label: 'GALLEY & LAVATORY 2' },
      { type: 'cabin_header', label: 'ECONOMY CLASS (3-3-3 DREAMLINER)' },
      { row: 28, classKey: 'eco', isExit: true, layout: ['A', 'B', 'C', null, 'D', 'E', 'F', null, 'G', 'H', 'J'] },
      { row: 29, classKey: 'eco', missingWin: ['A', 'J'], layout: ['A', 'B', 'C', null, 'D', 'E', 'F', null, 'G', 'H', 'J'] },
      { row: 30, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', null, 'G', 'H', 'J'] },
      { row: 31, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', null, 'G', 'H', 'J'] },
      { row: 32, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', null, 'G', 'H', 'J'] },
      { row: 33, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', null, 'G', 'H', 'J'] },
    ]
  },
  OZ_A388: {
    id: 'OZ_A388',
    airline: '아시아나항공 (Asiana Airlines)',
    aircraft: 'Airbus A380-800 (495석 복층 초대형)',
    total: 495,
    classes: [
      { name: '비즈니스 스마티움', key: 'business', color: '#1E3A8A', count: 66, pitch: '196 cm (77")', width: '56 cm (22")', recline: '180° 풀플랫', platform: '상층 1-2-1 지그재그 전석 통로 직결 배치' },
      { name: '이코노미 클래스', key: 'eco', color: '#1F2937', count: 429, pitch: '84 cm (33")', width: '48 cm (18.9")', recline: '115°', platform: '하층 3-4-3 광폭 인체공학 슬림 시트' },
    ],
    gallery: [
      { badge: 'BUSINESS', title: '비즈니스 스마티움 1-2-1', url: '/static/seat_refs/oz_a388_smartium.jpg' },
      { badge: 'ECONOMY', title: 'A380 메인데크 이코노미', url: '/static/seat_refs/cabin_real_widebody.jpg' },
      { badge: 'LOPA', title: 'A380 도면 (LOPA)', url: '/static/seat_refs/a380_seatmap.png' },
    ],
    rows: [
      { type: 'cabin_header', label: 'UPPER DECK - BUSINESS SMARTIUM (1-2-1)' },
      { row: 10, classKey: 'business', layout: ['A', null, 'E', 'F', null, 'K'] },
      { row: 11, classKey: 'business', layout: ['A', null, 'E', 'F', null, 'K'] },
      { row: 12, classKey: 'business', layout: ['A', null, 'E', 'F', null, 'K'] },
      { row: 14, classKey: 'business', layout: ['A', null, 'E', 'F', null, 'K'] },
      { type: 'divider', label: 'BAR LOUNGE & LAVATORY' },
      { type: 'cabin_header', label: 'MAIN DECK - ECONOMY (3-4-3)' },
      { row: 30, classKey: 'eco', isExit: true, layout: ['A', 'B', 'C', null, 'D', 'E', 'F', 'G', null, 'H', 'J', 'K'] },
      { row: 31, classKey: 'eco', missingWin: ['A', 'K'], layout: ['A', 'B', 'C', null, 'D', 'E', 'F', 'G', null, 'H', 'J', 'K'] },
      { row: 32, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', 'G', null, 'H', 'J', 'K'] },
      { row: 33, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', 'G', null, 'H', 'J', 'K'] },
    ]
  },
  '7C_B738': {
    id: '7C_B738',
    airline: '제주항공 (Jeju Air)',
    aircraft: 'Boeing 737-800 (189석 단일 클래스)',
    total: 189,
    classes: [
      { name: '앞좌석 · 비상구석 (Extra)', key: 'mextra', color: '#065F46', count: 18, pitch: '86~97 cm (34~38")', width: '43 cm (17")', recline: '7 cm', platform: '1~2열 앞좌석 및 15~16열 비상구 광폭 레그룸' },
      { name: '일반석 (Economy 3-3)', key: 'eco', color: '#1F2937', count: 171, pitch: '74~76 cm (29~30")', width: '43 cm (17")', recline: '5 cm', platform: '단거리 고밀도 3-3 슬림라인 가죽 시트' }
    ],
    gallery: [
      { badge: 'ECONOMY 3-3', title: 'B737-800 3-3 객실', url: '/static/seat_refs/a3_a20n_economy.jpg' },
      { badge: 'CABIN 360°', title: '전방 엔트리 & 도어 360°', url: '/static/seat_refs/fwd_entry_360.jpg' }
    ],
    rows: [
      { type: 'cabin_header', label: 'FRONT EXTRA / ECONOMY (3-3) · 189석' },
      { row: 1, classKey: 'mextra', isExit: true, layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 2, classKey: 'mextra', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      ...Array.from({length: 12}, (_, i) => ({ row: i + 3, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] })),
      { type: 'wing_start', label: 'MAIN WING / OVERWING EXIT' },
      { row: 15, classKey: 'mextra', isExit: true, layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 16, classKey: 'mextra', isExit: true, layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { type: 'wing_end', label: 'MAIN WING REAR' },
      ...Array.from({length: 15}, (_, i) => ({ row: i + 17, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] })),
      { row: 32, classKey: 'eco', layout: [null, null, null, null, 'D', 'E', 'F'] },
      { type: 'divider', label: 'REAR GALLEY & LAVATORIES' }
    ]
  },
  TW_A333: {
    id: 'TW_A333',
    airline: "티웨이항공 (T'way Air)",
    aircraft: 'Airbus A330-300 (347석 중장거리)',
    total: 347,
    classes: [
      { name: '비즈니스 세이버', key: 'business', color: '#1E3A8A', count: 12, pitch: '150 cm (59")', width: '51 cm (20")', recline: '165° 플랫베드', platform: '2-2-2 앵글드 플랫 · 인천-시드니/유럽 노선' },
      { name: '이코노미 클래스', key: 'eco', color: '#1F2937', count: 335, pitch: '81 cm (32")', width: '44 cm (17.5")', recline: '15 cm', platform: '2-4-2 커플 친화 배열 · USB 충전 포트' }
    ],
    gallery: [
      { badge: 'BUSINESS', title: '비즈니스 세이버 2-2-2', url: '/static/seat_refs/oz_a388_smartium.jpg' },
      { badge: 'ECONOMY 2-4-2', title: 'A330 광폭 객실 360°', url: '/static/seat_refs/aft_cabin_360.jpg' }
    ],
    rows: [
      { type: 'cabin_header', label: 'BUSINESS SAVER (2-2-2) · 12석' },
      { row: 1, classKey: 'business', layout: ['A', 'B', null, 'D', 'E', null, 'G', 'H'] },
      { row: 2, classKey: 'business', layout: ['A', 'B', null, 'D', 'E', null, 'G', 'H'] },
      { type: 'divider', label: 'EXIT DOOR 2 & GALLEY' },
      { type: 'cabin_header', label: 'ECONOMY (2-4-2) · 335석' },
      { row: 10, classKey: 'eco', isExit: true, layout: ['A', 'B', null, 'C', 'D', 'E', 'F', null, 'G', 'H'] },
      ...Array.from({length: 10}, (_, i) => ({ row: i + 11, classKey: 'eco', layout: ['A', 'B', null, 'C', 'D', 'E', 'F', null, 'G', 'H'] })),
      { type: 'wing_start', label: 'MAIN WING FRONT' },
      ...Array.from({length: 12}, (_, i) => ({ row: i + 21, classKey: 'eco', layout: ['A', 'B', null, 'C', 'D', 'E', 'F', null, 'G', 'H'] })),
      { type: 'wing_end', label: 'MAIN WING REAR' },
      { row: 33, classKey: 'eco', isExit: true, layout: ['A', 'B', null, 'C', 'D', 'E', 'F', null, 'G', 'H'] },
      ...Array.from({length: 10}, (_, i) => ({ row: i + 34, classKey: 'eco', layout: ['A', 'B', null, 'C', 'D', 'E', 'F', null, 'G', 'H'] })),
    ]
  },
  LJ_B772: {
    id: 'LJ_B772',
    airline: '진에어 (Jin Air)',
    aircraft: 'Boeing 777-200ER (393석 지니플러스)',
    total: 393,
    classes: [
      { name: '지니플러스 (JINI PLUS)', key: 'peco', color: '#581C87', count: 48, pitch: '91 cm (36")', width: '46 cm (18")', recline: '15 cm', platform: '3-3-3 앞좌석 대비 +15cm 여유 피치' },
      { name: '일반석 (Economy 3-4-3)', key: 'eco', color: '#1F2937', count: 345, pitch: '79~81 cm (31~32")', width: '43 cm (17")', recline: '12 cm', platform: '3-4-3 광동체 대량 수송 배열' }
    ],
    gallery: [
      { badge: 'JINI PLUS', title: '지니플러스 36" 레그룸', url: '/static/seat_refs/widebody_peco_cabin.jpg' },
      { badge: 'ECONOMY', title: 'B777-200ER 메인 캐빈 360°', url: '/static/seat_refs/aft_cabin_360.jpg' }
    ],
    rows: [
      { type: 'cabin_header', label: 'JINI PLUS (3-3-3 · 36" PITCH) · 48석' },
      { row: 30, classKey: 'peco', isExit: true, layout: ['A', 'B', 'C', null, 'D', 'E', 'F', null, 'G', 'H', 'J'] },
      ...Array.from({length: 4}, (_, i) => ({ row: i + 31, classKey: 'peco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', null, 'G', 'H', 'J'] })),
      { type: 'divider', label: 'EXIT DOOR 3 & LAVATORY' },
      { type: 'cabin_header', label: 'ECONOMY CLASS (3-4-3) · 345석' },
      { row: 36, classKey: 'eco', isExit: true, layout: ['A', 'B', 'C', null, 'D', 'E', 'F', 'G', null, 'H', 'J', 'K'] },
      ...Array.from({length: 12}, (_, i) => ({ row: i + 37, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', 'G', null, 'H', 'J', 'K'] })),
    ]
  },
  QR_B77W: {
    id: 'QR_B77W',
    airline: '카타르 항공 (Qatar Airways)',
    aircraft: 'Boeing 777-300ER Qsuite (354석)',
    total: 354,
    classes: [
      { name: 'Qsuite Business', key: 'business', color: '#831843', count: 42, pitch: '262 cm (103")', width: '55 cm (21.5")', recline: '180° 풀플랫', platform: '세계 최고 비즈니스석! 슬라이딩 도어 더블베드 & 4인 콰드 스위트' },
      { name: 'Economy Class', key: 'eco', color: '#1F2937', count: 312, pitch: '79~81 cm (31~32")', width: '43 cm (17")', recline: '120°', platform: '3-4-3 배열 Oryx One 터치 IFE 스크린' },
    ],
    gallery: [
      { badge: 'QSUITE', title: 'Qsuite 더블베드 도어 스위트', url: '/static/seat_refs/qr_qsuite_biz.jpg' },
      { badge: 'ECONOMY', title: '카타르 B777 이코노미 360°', url: '/static/seat_refs/aft_cabin_360.jpg' },
      { badge: 'GALLEY', title: 'B777 갤리 & 비상구', url: '/static/seat_refs/galley_360.jpg' },
    ],
    rows: [
      { type: 'cabin_header', label: 'QSUITE (1-2-1 FORWARD & AFT FACING)' },
      { row: 1, classKey: 'business', layout: ['A', null, 'E', 'F', null, 'K'] },
      { row: 2, classKey: 'business', layout: ['B', null, 'D', 'G', null, 'J'] },
      { row: 3, classKey: 'business', layout: ['A', null, 'E', 'F', null, 'K'] },
      { row: 4, classKey: 'business', layout: ['B', null, 'D', 'G', null, 'J'] },
      { type: 'wing_start', label: 'MAIN WING / EXIT DOOR 2' },
      { type: 'divider', label: 'LAVATORY & PREMIUM GALLEY' },
      { type: 'cabin_header', label: 'ECONOMY CLASS (3-4-3)' },
      { row: 16, classKey: 'eco', isExit: true, layout: ['A', 'B', 'C', null, 'D', 'E', 'F', 'G', null, 'H', 'J', 'K'] },
      { row: 17, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', 'G', null, 'H', 'J', 'K'] },
      { row: 18, classKey: 'eco', missingWin: ['A', 'K'], layout: ['A', 'B', 'C', null, 'D', 'E', 'F', 'G', null, 'H', 'J', 'K'] },
      { row: 19, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', 'G', null, 'H', 'J', 'K'] },
    ]
  },
  SQ_A359: {
    id: 'SQ_A359',
    airline: '싱가포르 항공 (Singapore Airlines)',
    aircraft: 'Airbus A350-900 Long Haul (253석)',
    total: 253,
    classes: [
      { name: 'Business Class', key: 'business', color: '#1E3A8A', count: 42, pitch: '198 cm (78")', width: '71 cm (28" 광폭)', recline: '180° 풀플랫', platform: '동급 최대 28인치 광폭 가죽 시트 · 1-2-1 전석 통로 직결' },
      { name: 'Premium Economy', key: 'peco', color: '#581C87', count: 24, pitch: '97 cm (38")', width: '48 cm (19")', recline: '20 cm (8")', platform: '2-4-2 송아지 가죽 레그레스트 · Book the Cook 기내식' },
      { name: 'Economy Class', key: 'eco', color: '#1F2937', count: 187, pitch: '81 cm (32")', width: '46 cm (18")', recline: '15 cm', platform: '3-3-3 6방향 조절 헤드레스트 · 11.1인치 터치 모니터' },
    ],
    gallery: [
      { badge: 'BUSINESS', title: 'SQ 28인치 광폭 가죽 비즈니스', url: '/static/seat_refs/sq_a359_biz.jpg' },
      { badge: 'PREMIUM', title: 'SQ 프리미엄 이코노미 2-4-2', url: '/static/seat_refs/widebody_peco_cabin.jpg' },
      { badge: 'ECONOMY', title: 'A350 이코노미 캐빈 360°', url: '/static/seat_refs/aft_cabin_360.jpg' },
    ],
    rows: [
      { type: 'cabin_header', label: 'LONG-HAUL BUSINESS (1-2-1 EXTRA WIDE)' },
      { row: 11, classKey: 'business', layout: ['A', null, 'D', 'F', null, 'K'] },
      { row: 12, classKey: 'business', layout: ['A', null, 'D', 'F', null, 'K'] },
      { row: 14, classKey: 'business', layout: ['A', null, 'D', 'F', null, 'K'] },
      { type: 'divider', label: 'PREMIUM GALLEY & EXIT' },
      { type: 'cabin_header', label: 'PREMIUM ECONOMY (2-4-2)' },
      { row: 31, classKey: 'peco', layout: ['A', 'C', null, 'D', 'E', 'F', 'H', null, 'J', 'K'] },
      { row: 32, classKey: 'peco', layout: ['A', 'C', null, 'D', 'E', 'F', 'H', null, 'J', 'K'] },
      { type: 'cabin_header', label: 'ECONOMY CLASS (3-3-3)' },
      { row: 41, classKey: 'eco', isExit: true, layout: ['A', 'B', 'C', null, 'D', 'E', 'F', null, 'G', 'H', 'K'] },
      { row: 42, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', null, 'G', 'H', 'K'] },
    ]
  },
  DL_A359: {
    id: 'DL_A359',
    airline: '델타 항공 (Delta Air Lines)',
    aircraft: 'Airbus A350-900 (306석 플래그십)',
    total: 306,
    classes: [
      { name: 'Delta One Suite', key: 'first', color: '#831843', count: 32, pitch: '196 cm (77")', width: '56 cm (22")', recline: '180° 풀플랫', platform: '전석 풀하이트 슬라이딩 도어 장착 독립 스위트' },
      { name: 'Delta Premium Select', key: 'peco', color: '#581C87', count: 48, pitch: '97 cm (38")', width: '47 cm (18.5")', recline: '18 cm (7")', platform: '2-4-2 접이식 레그레스트 및 메모리폼 쿠션' },
      { name: 'Main Cabin', key: 'eco', color: '#1F2937', count: 226, pitch: '79~81 cm (31~32")', width: '45 cm (17.5")', recline: '10 cm', platform: '3-3-3 Delta Studio 고화질 터치 IFE' },
    ],
    gallery: [
      { badge: 'DELTA ONE', title: '델타 원 도어 스위트 1-2-1', url: '/static/seat_refs/dl_a359_deltaone.jpg' },
      { badge: 'PREMIUM', title: '델타 프리미엄 셀렉트 2-4-2', url: '/static/seat_refs/widebody_peco_cabin.jpg' },
      { badge: 'ECONOMY', title: 'A350 메인 캐빈 360°', url: '/static/seat_refs/aft_cabin_360.jpg' },
    ],
    rows: [
      { type: 'cabin_header', label: 'DELTA ONE SUITES (1-2-1 FULL SLIDING DOOR)' },
      { row: 1, classKey: 'first', layout: ['A', null, 'B', 'C', null, 'D'] },
      { row: 2, classKey: 'first', layout: ['A', null, 'B', 'C', null, 'D'] },
      { row: 3, classKey: 'first', layout: ['A', null, 'B', 'C', null, 'D'] },
      { type: 'divider', label: 'GALLEY & EXIT 2' },
      { type: 'cabin_header', label: 'DELTA PREMIUM SELECT (2-4-2)' },
      { row: 20, classKey: 'peco', layout: ['A', 'B', null, 'C', 'D', 'E', 'F', null, 'G', 'H'] },
      { row: 21, classKey: 'peco', layout: ['A', 'B', null, 'C', 'D', 'E', 'F', null, 'G', 'H'] },
      { type: 'cabin_header', label: 'MAIN CABIN (3-3-3)' },
      { row: 30, classKey: 'eco', isExit: true, layout: ['A', 'B', 'C', null, 'D', 'E', 'F', null, 'G', 'H', 'J'] },
      { row: 31, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', null, 'G', 'H', 'J'] },
    ]
  }
};

const POPULAR_3D_FLEETS = [
  { id: 'lufthansa', name: 'Lufthansa', aircraft: 'Airbus A350 / B747-8 Allegris', url: '/static/seat_refs/ey_b789_studio.jpg' },
  { id: 'global_airlines', name: 'Global Airlines', aircraft: 'Airbus A380 퍼스트·웰컴 라운지', url: '/static/seat_refs/ek_a380_first.jpg' },
  { id: 'wizz_air', name: 'Wizz Air', aircraft: 'Airbus A321neo 슬림라인 360°', url: '/static/seat_refs/a3_a20n_economy.jpg' },
  { id: 'indigo', name: 'IndiGo', aircraft: 'Airbus A320neo 스마트 시트 뷰', url: '/static/seat_refs/sk_a320_cabin.jpg' },
  { id: 'american', name: 'American Airlines', aircraft: 'Boeing 777-300ER 플래그십 비즈니스', url: '/static/seat_refs/biz_360.jpg' },
  { id: 'southwest', name: 'Southwest Airlines', aircraft: 'Boeing 737 MAX 하트 인테리어', url: '/static/seat_refs/aft_cabin_360.jpg' },
  { id: 'norse', name: 'Norse Atlantic Airways', aircraft: 'Boeing 787-9 프리미엄 캐빈 뷰', url: '/static/seat_refs/widebody_peco_cabin.jpg' },
  { id: 'air_china', name: 'Air China', aircraft: 'Airbus A350-900 리버스 헤링본', url: '/static/seat_refs/qr_qsuite_biz.jpg' },
];

let currentAcKey = 'A3_A20N';
let allSeatList = [];
let selectedSeatObj = null;

function escapeHtml(str) {
  return String(str ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

function renderPopular3DGrid() {
  const container = document.getElementById('popular-3d-grid');
  if (!container) return;
  container.innerHTML = POPULAR_3D_FLEETS.map(p => `
    <div class="popular-3d-card" onclick="openPopular3D('${escapeHtml(p.id)}', true)">
      <div style="position:relative; width:100%; height:96px; overflow:hidden;">
        <img src="${escapeHtml(p.url)}" class="popular-3d-thumb" alt="${escapeHtml(p.name)}">
        <div class="popular-3d-badge">360° 🔄</div>
      </div>
      <div class="popular-3d-title-wrap">
        <div class="popular-3d-airline">${escapeHtml(p.name)}</div>
        <div class="popular-3d-aircraft">${escapeHtml(p.aircraft)}</div>
      </div>
    </div>
  `).join('');
}

function openPopular3D(id, autoRotate = false) {
  const fleet = POPULAR_3D_FLEETS.find(f => f.id === id) || POPULAR_3D_FLEETS[0];
  openVrOverlayForUrl(fleet.url, `${fleet.name} · ${fleet.aircraft}`);
  if (autoRotate) {
    toggleAutoRotate(true);
  }
}

// =========================================================================
// UI Render: 2D Layout & Specs Panel
// =========================================================================
function renderPage() {
  const data = FLEET_DATA[currentAcKey];
  allSeatList = [];

  // 1. Header & Headline
  document.getElementById('plane-title').textContent = `${data.airline} · ${data.aircraft}`;
  document.getElementById('plane-sub').textContent = data.classes.map(c => c.name).join(' · ');
  document.getElementById('plane-total-badge').textContent = `총 ${data.total}석`;

  // 2. Capacity Bar
  const capBar = document.getElementById('cap-bar');
  const capLabels = document.getElementById('cap-labels');
  capBar.innerHTML = '';
  capLabels.innerHTML = '';
  data.classes.forEach(c => {
    const pct = ((c.count / data.total) * 100).toFixed(1);
    const seg = document.createElement('div');
    seg.className = 'cap-seg';
    seg.style.width = `${pct}%`;
    seg.style.background = c.color;
    seg.title = `${c.name}: ${c.count}석 (${pct}%)`;
    capBar.appendChild(seg);

    const lbl = document.createElement('span');
    lbl.innerHTML = `<span class="cap-dot" style="background:${c.color}"></span>${c.name} (${c.count}석)`;
    capLabels.appendChild(lbl);
  });

  // 2-1. Seatmap Legend & Quick Jump Bar
  const legendBar = document.getElementById('seatmap-legend-bar');
  if (legendBar) {
    legendBar.innerHTML = data.classes.map(c => `
      <button type="button" class="legend-chip" onclick="scrollToCabinClass('${escapeHtml(c.key)}')">
        <span class="legend-swatch" style="background:${escapeHtml(c.color)}"></span>
        <span>${escapeHtml(c.name.split('(')[0].trim())}</span>
      </button>
    `).join('') + `
      <span class="legend-chip" style="cursor:default;"><span class="legend-swatch" style="background:#38BDF8"></span>창문</span>
      <span class="legend-chip" style="cursor:default;"><span class="legend-swatch" style="background:#10B981"></span>비상구</span>
    `;
  }

  // 3. Specs Table & AeroLOPA Amenity Badges (Power / IFE / WiFi Quality)
  const CABIN_AMENITIES = {
    KE_B77W: { power: '전석 110V AC + USB-A', ife: '11.1"~24" 4K 터치 AVOD', wifi: '기내 Wi-Fi 미지원(일부 순차)', tier: 'Basic' },
    KE_B78X: { power: '전석 110V AC + USB-C 60W', ife: '13.3"~24" 4K QLED AVOD', wifi: '초고속 기내 Wi-Fi (Viasat)', tier: 'Best' },
    AA_B77W: { power: '전석 AC 전원 + USB-A', ife: '9"~16" Panasonic eX3', wifi: '유료 고속 Wi-Fi (Panasonic)', tier: 'Better' },
    OZ_A388: { power: '전석 AC 전원 + USB-A', ife: '11.1"~32" HD AVOD', wifi: '기내 Wi-Fi 미지원', tier: 'Basic' },
    QR_B77W: { power: '전석 AC 전원 + USB-A/C', ife: '10.6"~21.5" Oryx One', wifi: 'Starlink 초고속 무료 Wi-Fi', tier: 'Best' },
    EY_B789: { power: '전석 AC + USB-A', ife: '11.1"~18.5" E-BOX', wifi: '고속 Wi-Fi (유료/패키지)', tier: 'Better' },
    EK_A388: { power: '전석 AC + USB-A/HDMI', ife: '13.3"~32" ice 4K', wifi: '고속 Wi-Fi (회원 무료/유료)', tier: 'Better' },
    SQ_A359: { power: '전석 AC + USB-A', ife: '11.1"~18" KrisWorld', wifi: 'KrisFlyer 전 좌석 무료 Wi-Fi', tier: 'Best' },
    DL_A359: { power: '전석 AC + USB-A/C', ife: '10.1"~18.5" Delta Studio', wifi: 'SkyMiles 무료 고속 Wi-Fi', tier: 'Best' },
    '7C_B738': { power: 'USB-A (일부 기체)', ife: '개인 모바일 스트리밍(BYOD)', wifi: '기내 Wi-Fi 미지원', tier: 'Basic' },
    TW_A333: { power: '비즈니스 AC + 전석 USB', ife: '태블릿 거치대 / BYOD', wifi: '기내 Wi-Fi 미지원', tier: 'Basic' },
    LJ_B772: { power: '전석 USB-A + 일부 AC', ife: 'JINI PLAY 무선 스트리밍', wifi: '기내 Wi-Fi 미지원', tier: 'Basic' },
    A3_A20N: { power: '전석 USB-A/C 고속충전', ife: 'Stream Wi-Fi 포털 (BYOD)', wifi: 'Aegean Wi-Fi Onboard', tier: 'Good' },
    SK_A320: { power: '전석 고출력 USB', ife: '개인 기기 스트리밍 (BYOD)', wifi: 'EuroBonus 무료 고속 Wi-Fi', tier: 'Better' }
  };
  const amBar = document.getElementById('cabin-amenity-bar');
  if (amBar) {
    const am = CABIN_AMENITIES[currentAcKey] || { power: 'AC/USB 전원', ife: 'AVOD', wifi: 'Wi-Fi', tier: 'Good' };
    const tierCol = am.tier === 'Best' ? '#10B981' : (am.tier === 'Better' ? '#38BDF8' : (am.tier === 'Good' ? '#FBBF24' : '#94A3B8'));
    amBar.innerHTML = `
      <span class="filter-chip" style="border-color:rgba(56,189,248,0.4); color:#E0F2FE;">🔌 ${escapeHtml(am.power)}</span>
      <span class="filter-chip" style="border-color:rgba(168,85,247,0.4); color:#F3E8FF;">📺 ${escapeHtml(am.ife)}</span>
      <span class="filter-chip" style="border-color:${tierCol}; color:${tierCol}; font-weight:800;">📶 Wi-Fi [${escapeHtml(am.tier)}] · ${escapeHtml(am.wifi)}</span>
    `;
  }

  const tbody = document.getElementById('specs-tbody');
  tbody.innerHTML = data.classes.map(c => `
    <tr>
      <td class="specs-class-name">
        <span class="cap-dot" style="background:${escapeHtml(c.color)}"></span>
        <b>${escapeHtml(c.name)}</b>
      </td>
      <td>${c.count}석</td>
      <td><b>${escapeHtml(c.pitch)}</b></td>
      <td>${escapeHtml(c.width)}</td>
      <td>${escapeHtml(c.recline)}</td>
      <td><small style="color:#E2E8F0;">${escapeHtml(c.platform)}</small></td>
    </tr>
  `).join('');

  // 4. Gallery Grid (클래스 뱃지 포함 고시안성 실사 카드 -> 클릭 시 16:9 고화질 라이트박스)
  const gallery = document.getElementById('gallery-grid');
  gallery.innerHTML = data.gallery.map(g => `
    <div class="gallery-item" onclick="openPhotoLightbox('${escapeHtml(g.url)}', '${escapeHtml(g.title)}', '${escapeHtml(g.badge || 'CABIN')}')">
      <img src="${escapeHtml(g.url)}" alt="${escapeHtml(g.title)}">
      ${g.badge ? `<span class="gallery-class-badge">${escapeHtml(g.badge)}</span>` : ''}
      <div class="gallery-label">
        <span>${escapeHtml(g.title)}</span>
        <span style="color:var(--cyan); font-size:11px;">확대 보기 🔍</span>
      </div>
    </div>
  `).join('');

  // 5. Popular 3D Cabins Collection
  renderPopular3DGrid();

  // 5.5 Wing View Indicator Helper
  const WING_ROW_RANGES = {
    KE_B77W: [30, 39], KE_B78X: [30, 39], AA_B77W: [21, 32], OZ_A388: [31, 42],
    QR_B77W: [21, 31], EY_B789: [20, 30], EK_A388: [48, 63], SQ_A359: [42, 52],
    DL_A359: [31, 40], '7C_B738': [12, 20], TW_A333: [26, 36], LJ_B772: [31, 40],
    A3_A20N: [10, 18], SK_A320: [10, 18]
  };
  window.getWingViewInfo = function(acKey, row, isWindow, isMissingWin) {
    if (!isWindow || isMissingWin) return null;
    const rng = WING_ROW_RANGES[acKey];
    if (!rng) return null;
    if (row >= rng[0] && row <= rng[1]) {
      return { type: 'over', badge: '🪽 날개 위 · 지상 시야 일부 제한', short: '🪽 날개 위' };
    }
    if ((row >= rng[0] - 2 && row < rng[0]) || (row > rng[1] && row <= rng[1] + 2)) {
      return { type: 'scenic', badge: '📸 날개·엔진 구도 명당', short: '📸 뷰 명당' };
    }
    return null;
  };

  // 6. 2D Seatmap Rows (SeatMaps.com 스타일 깔끔한 에어로 캡슐)
  const rowsContainer = document.getElementById('seat-rows-container');
  rowsContainer.innerHTML = '';

  data.rows.forEach(item => {
    if (item.type === 'cabin_header') {
      const h = document.createElement('div');
      h.style.cssText = 'font-size:10.5px; font-weight:800; color:var(--text-muted); margin:12px 0 4px; text-transform:uppercase; letter-spacing:0.5px;';
      h.textContent = item.label;
      rowsContainer.appendChild(h);
      return;
    }
    if (item.type === 'divider') {
      const d = document.createElement('div');
      d.className = 'cabin-divider';
      d.innerHTML = `<span>🚻 ${item.label}</span><span>🚪 EXIT</span>`;
      rowsContainer.appendChild(d);
      return;
    }
    if (item.type === 'wing_start' || item.type === 'wing_end') {
      const w = document.createElement('div');
      w.className = 'wing-indicator';
      w.innerHTML = `<span>◀ WING</span><span>${item.label}</span><span>WING ▶</span>`;
      rowsContainer.appendChild(w);
      return;
    }

    // Seat Row
    const rowDiv = document.createElement('div');
    rowDiv.className = 'seat-row';

    // Left window mark (SeatMaps 스타일 타원형 캡슐 - 이모지 제거)
    const winL = document.createElement('span');
    const hasMissingWinL = (item.missingWin && item.missingWin.includes('A'));
    winL.className = 'fuselage-win-pill' + (hasMissingWinL ? ' missing' : '');
    winL.title = hasMissingWinL ? '창문 없는 벽면 (Missing Window)' : '기내 창문 (Fuselage Window)';
    rowDiv.appendChild(winL);

    // Row number
    const num = document.createElement('span');
    num.className = 'row-num';
    num.textContent = item.row;
    rowDiv.appendChild(num);

    // Seats in row
    item.layout.forEach(col => {
      if (!col) {
        const gap = document.createElement('span');
        gap.className = 'aisle-space';
        rowDiv.appendChild(gap);
        return;
      }

      const seatCode = `${item.row}${col}`;
      const isMissingWin = (item.missingWin && item.missingWin.includes(col));
      const isBestSeat = !isMissingWin && (item.isExit || item.classKey === 'first' || item.classKey === 'business');
      const seatObj = {
        code: seatCode,
        row: item.row,
        col: col,
        classKey: item.classKey,
        className: data.classes.find(c => c.key === item.classKey)?.name || 'Economy',
        isExit: !!item.isExit,
        isMissingWin: isMissingWin,
        isBest: isBestSeat,
        isWindow: (col === 'A' || col === 'J' || col === 'K' || col === 'L' || (item.layout.filter(x=>x).length <= 6 && col === 'F')),
        isAisle: (col === 'C' || col === 'D' || col === 'G' || col === 'H'),
      };
      allSeatList.push(seatObj);

      const btn = document.createElement('button');
      const ratingCls = isMissingWin ? ' rating-red' : (isBestSeat ? ' rating-green' : '');
      btn.className = `seat-btn ${item.classKey}` + (isMissingWin ? ' missing-win' : '') + (item.isExit ? ' exit-row' : '') + ratingCls;
      btn.dataset.seatCode = seatCode;
      // 에게안 항공 A320neo 비즈니스 중간석 블록 & 전용 테이블 트레이 표시
      if (currentAcKey === 'A3_A20N' && item.classKey === 'business' && (col === 'B' || col === 'E')) {
        btn.textContent = '🍸';
        btn.title = `${seatCode} 비즈니스 전용 칵테일 테이블 트레이 (중간석 블록)`;
        btn.style.background = '#0F172A';
        btn.style.borderColor = '#F59E0B';
      } else {
        btn.textContent = col;
        const wingInfo = getWingViewInfo(currentAcKey, item.row, seatObj.isWindow, isMissingWin);
        btn.title = `${seatCode} (${seatObj.className})${isMissingWin ? ' · ⚠️ 창문 없음' : ''}${item.isExit ? ' · 🚪 비상구' : ''}${wingInfo ? ' · ' + wingInfo.badge : ''}`;
      }
      btn.onclick = (e) => { onSeatClick(seatObj, e); };
      rowDiv.appendChild(btn);
    });

    // Right window mark (SeatMaps 스타일 타원형 캡슐 - 이모지 제거)
    const lastCol = item.layout[item.layout.length - 1] || 'F';
    const winR = document.createElement('span');
    const hasMissingWinR = (item.missingWin && item.missingWin.includes(lastCol));
    winR.className = 'fuselage-win-pill' + (hasMissingWinR ? ' missing' : '');
    winR.title = hasMissingWinR ? '창문 없는 벽면 (Missing Window)' : '기내 창문 (Fuselage Window)';
    rowDiv.appendChild(winR);

    rowsContainer.appendChild(rowDiv);
  });

  applySeatFilter();
  updateSunnySide();
}

let activeSeatFilter = 'all';
let isCompareMode = false;
let compareSeats = [];
let lightboxCurrentUrl = '';
let lightboxCurrentTitle = '';
let isVrNightMood = false;

function setSeatFilter(filter) {
  activeSeatFilter = filter;
  document.querySelectorAll('#smart-filter-bar .filter-chip[data-filter]').forEach(btn => {
    btn.classList.toggle('active', btn.dataset.filter === filter);
  });
  applySeatFilter();
}

function applySeatFilter() {
  document.querySelectorAll('#seat-rows-container .seat-btn').forEach(btn => {
    const code = btn.dataset.seatCode;
    const s = allSeatList.find(x => x.code === code);
    if (!s) return;
    let match = true;
    if (activeSeatFilter === 'best') match = s.isBest;
    else if (activeSeatFilter === 'window') match = s.isWindow && !s.isMissingWin;
    else if (activeSeatFilter === 'aisle') match = s.isAisle;
    else if (activeSeatFilter === 'exit') match = s.isExit;
    btn.classList.toggle('dimmed', !match);
    btn.classList.toggle('compared', compareSeats.some(c => c.code === code));
  });
}

function toggleCompareMode() {
  isCompareMode = !isCompareMode;
  const btn = document.getElementById('btn-compare-mode');
  if (btn) btn.classList.toggle('compare-active', isCompareMode);
}

function toggleCompareSeat(seat) {
  const idx = compareSeats.findIndex(s => s.code === seat.code);
  if (idx >= 0) {
    compareSeats.splice(idx, 1);
  } else {
    if (compareSeats.length >= 3) compareSeats.shift();
    compareSeats.push(seat);
  }
  renderCompareDrawer();
  applySeatFilter();
}

function clearCompareSeats() {
  compareSeats = [];
  renderCompareDrawer();
  applySeatFilter();
}

function renderCompareDrawer() {
  const drawer = document.getElementById('compare-drawer');
  const grid = document.getElementById('compare-grid');
  const cntLbl = document.getElementById('compare-count-lbl');
  const btn = document.getElementById('btn-compare-mode');
  if (btn) btn.textContent = `⚖️ 비교 (${compareSeats.length}/3)`;
  if (cntLbl) cntLbl.textContent = compareSeats.length;
  if (!drawer || !grid) return;

  if (compareSeats.length === 0) {
    drawer.classList.remove('active');
    grid.innerHTML = '';
    return;
  }

  drawer.classList.add('active');
  const curFleet = FLEET_DATA[currentAcKey];
  grid.innerHTML = compareSeats.map(s => {
    const cls = curFleet.classes.find(c => c.key === s.classKey) || curFleet.classes[0];
    const simPitch = (s.classKey === 'first' || s.classKey === 'business') ? 60 : ((s.classKey === 'peco' || s.classKey === 'mextra') ? 36 : 31);
    const seatType = s.isExit ? '🚪 비상구석' : (s.isWindow ? '🪟 창가석' : (s.isAisle ? '🚶 통로석' : '중간석'));
    const wingInfo = getWingViewInfo(currentAcKey, s.row, s.isWindow, s.isMissingWin);
    return `
      <div class="compare-col">
        <div style="display:flex; justify-content:space-between; align-items:center;">
          <b style="font-size:15px; color:var(--gold-light);">${escapeHtml(s.code)}</b>
          <button class="filter-chip" style="padding:2px 7px;" onclick="toggleCompareSeat({code:'${escapeHtml(s.code)}'})">제거</button>
        </div>
        <div style="color:#FFF; font-weight:800;">${escapeHtml(cls.name)}</div>
        <div style="color:#CBD5E1;">피치: <b>${escapeHtml(cls.pitch)}</b> · 너비: ${escapeHtml(cls.width)}</div>
        <div style="color:${s.isMissingWin ? '#F87171' : '#34D399'}; font-weight:700;">
          ${seatType}${s.isMissingWin ? ' (⚠️ 창문 없음)' : (wingInfo ? ` · ${wingInfo.short}` : ' (창문 정렬 양호)')}
        </div>
        <div style="display:flex; gap:6px; margin-top:4px;">
          <button class="filter-chip active" onclick="openVrForSeatByCode('${escapeHtml(s.code)}')">360° VR</button>
          <a href="/simulator?pitch=${simPitch}&seat=${escapeHtml(s.code)}&class=${escapeHtml(s.classKey)}" target="_blank" class="filter-chip" style="text-decoration:none;">시뮬레이터</a>
        </div>
      </div>
    `;
  }).join('');
}

function openVrForSeatByCode(code) {
  const s = allSeatList.find(x => x.code === code);
  if (s) openVrForSeat(s);
}

function updateSunnySide() {
  const dir = document.getElementById('sunny-dir')?.value || 'east';
  const time = document.getElementById('sunny-time')?.value || 'am';
  const out = document.getElementById('sunny-result');
  if (!out) return;
  const advice = {
    'east_am': '☀️ <b>우측(J/K/F열)</b> 정면 햇빛 주의 · 그늘·스크린 시청은 <b style="color:#34D399">좌측(A열)</b> 추천',
    'east_pm': '🌅 <b>좌측(A열)</b> 후방 노을·햇빛 유입 · 눈부심 방지는 <b style="color:#34D399">우측(J/K/F열)</b> 추천',
    'west_am': '☀️ <b>좌측(A열)</b> 강한 남동쪽 햇빛 · 시원한 그늘은 <b style="color:#34D399">우측(J/K/F열)</b> 추천',
    'west_pm': '🌅 <b>좌측(A열)</b> 장시간 직사광선 주의 · 쾌적한 시야는 <b style="color:#34D399">우측(J/K/F열)</b> 추천',
    'south_am': '☀️ <b>좌측(A열)</b> 오전 동쪽 직사광선 · 눈부심 회피는 <b style="color:#34D399">우측(J/K/F열)</b> 추천',
    'south_pm': '🌅 <b>우측(J/K/F열)</b> 오후 서쪽 노을 유입 · 그늘·수면은 <b style="color:#34D399">좌측(A열)</b> 추천',
  };
  out.innerHTML = advice[`${dir}_${time}`] || advice['east_am'];
}

function openPhotoLightbox(url, title, badge) {
  lightboxCurrentUrl = url;
  lightboxCurrentTitle = title;
  const lb = document.getElementById('photo-lightbox');
  if (!lb) return;
  document.getElementById('lb-img').src = url;
  document.getElementById('lb-title').textContent = title;
  document.getElementById('lb-badge').textContent = badge || 'CABIN';
  lb.classList.add('active');
}

function closePhotoLightbox() {
  document.getElementById('photo-lightbox')?.classList.remove('active');
}

function switchLightboxToVr() {
  closePhotoLightbox();
  if (lightboxCurrentUrl) {
    openVrOverlayForUrl(lightboxCurrentUrl, lightboxCurrentTitle);
  }
}

function toggleVrNightMood() {
  isVrNightMood = !isVrNightMood;
  const btn = document.getElementById('btn-vr-night');
  const flatImg = document.getElementById('vr-flat-img');
  if (flatImg) {
    flatImg.style.filter = isVrNightMood ? 'brightness(0.65) hue-rotate(10deg)' : 'none';
  }
  if (vrRenderer && vrSphere) {
    if (isVrNightMood) {
      vrRenderer.toneMappingExposure = 0.78;
      vrSphere.material.color.setHex(0x93C5FD);
    } else {
      vrRenderer.toneMappingExposure = 1.35;
      vrSphere.material.color.setHex(0xFFFFFF);
    }
    vrSphere.material.needsUpdate = true;
  }
  if (btn) {
    btn.classList.toggle('primary', isVrNightMood);
    btn.textContent = isVrNightMood ? '☀️ 주간 조명 복귀' : '🌙 야간 무드';
  }
}

function onAircraftChange() {
  currentAcKey = document.getElementById('ac-select').value;
  clearCompareSeats();
  renderPage();
  showExplorerView();
}

function onSeatClick(seat, e) {
  if (isCompareMode || (e && e.shiftKey)) {
    toggleCompareSeat(seat);
    return;
  }
  selectedSeatObj = seat;
  // Mark selected
  document.querySelectorAll('.seat-btn').forEach(b => {
    b.classList.remove('selected');
    if (b.dataset.seatCode === seat.code) {
      b.classList.add('selected');
    }
  });

  // Open 3DSeatMapVR (Etihad Style)
  openVrForSeat(seat);
}

function openVrForFirstSeat() {
  const first = allSeatList.find(s => s.classKey === 'business') || allSeatList[0];
  if (first) onSeatClick(first);
}

function searchGoogleCurrentPlane() {
  const d = FLEET_DATA[currentAcKey];
  const q = `${d.airline} ${d.aircraft} cabin interior seat review`;
  window.open(`https://www.google.com/search?tbm=isch&q=${encodeURIComponent(q)}`, '_blank');
}


// =========================================================================
// 3DSeatMapVR (Etihad / SeatMaps 360°) WebGL Engine & Amenities System
// =========================================================================
// =========================================================================
// [Mode A] True Passenger First-Person Seated 3D Engine (착석 눈높이 1.15m 실측)
// =========================================================================
let vrScene, vrCamera, vrRenderer, vrSphere;
let seatBackGroup, trayTableMesh, ifeScreenMesh, windowWallGroup, armrestsGroup;
let vrYaw = 0, vrPitch = -0.05, vrFov = 75;
let isVrDragging = false, vrStartX = 0, vrStartY = 0;
let amenitiesVisible = true;
let isTrayOpen = false, ifeMode = 'map';
let ifeCanvas, ifeCtx, ifeTexture;
const texLoader = new THREE.TextureLoader();

function createIfeCanvasTexture() {
  ifeCanvas = document.createElement('canvas');
  ifeCanvas.width = 1024;
  ifeCanvas.height = 640;
  ifeCtx = ifeCanvas.getContext('2d');
  updateIfeCanvas();
  ifeTexture = new THREE.CanvasTexture(ifeCanvas);
  ifeTexture.encoding = THREE.sRGBEncoding;
  return ifeTexture;
}

function updateIfeCanvas() {
  if (!ifeCtx) return;
  const ctx = ifeCtx;
  const w = 1024, h = 640;

  if (ifeMode === 'map') {
    // Flight Map Screen
    ctx.fillStyle = '#061325';
    ctx.fillRect(0, 0, w, h);

    // Top Header
    ctx.fillStyle = '#0F2744';
    ctx.fillRect(0, 0, w, 70);
    ctx.fillStyle = '#38BDF8';
    ctx.font = 'bold 26px sans-serif';
    ctx.fillText('✈️ FLIGHT IN-AIR MOVING MAP · B777-300ER', 30, 45);
    ctx.fillStyle = '#FBBF24';
    ctx.font = 'bold 24px sans-serif';
    ctx.fillText('ICN ➔ JFK', w - 160, 45);

    // Grid lines
    ctx.strokeStyle = 'rgba(56, 189, 248, 0.15)';
    ctx.lineWidth = 1;
    for (let x = 0; x < w; x += 80) { ctx.beginPath(); ctx.moveTo(x, 70); ctx.lineTo(x, h - 100); ctx.stroke(); }
    for (let y = 70; y < h - 100; y += 60) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(w, y); ctx.stroke(); }

    // Flight Path Arc
    ctx.strokeStyle = '#FBBF24';
    ctx.lineWidth = 4;
    ctx.setLineDash([8, 8]);
    ctx.beginPath();
    ctx.moveTo(150, 380);
    ctx.quadraticCurveTo(512, 160, 870, 320);
    ctx.stroke();
    ctx.setLineDash([]);

    // Plane Icon
    ctx.fillStyle = '#FFFFFF';
    ctx.font = '36px sans-serif';
    ctx.fillText('✈️', 500, 240);

    // Bottom Flight Stats Bar
    ctx.fillStyle = '#0B1A2E';
    ctx.fillRect(0, h - 110, w, 110);
    ctx.fillStyle = '#94A3B8';
    ctx.font = '18px sans-serif';
    ctx.fillText('비행 고도 (ALTITUDE)', 50, h - 70);
    ctx.fillText('대지 속도 (GROUND SPEED)', 280, h - 70);
    ctx.fillText('바깥 기온 (TEMP)', 560, h - 70);
    ctx.fillText('남은 비행 시간 (TIME REMAINING)', 760, h - 70);

    ctx.fillStyle = '#FFFFFF';
    ctx.font = 'bold 28px sans-serif';
    ctx.fillText('37,000 FT', 50, h - 30);
    ctx.fillText('915 KM/H (570 MPH)', 280, h - 30);
    ctx.fillText('-54 °C', 560, h - 30);
    ctx.fillStyle = '#38BDF8';
    ctx.fillText('03 HR 45 MIN', 760, h - 30);
  } else {
    // In-flight Movie / Entertainment Screen
    ctx.fillStyle = '#0A0A0A';
    ctx.fillRect(0, 0, w, h);
    ctx.fillStyle = '#E11D48';
    ctx.fillRect(0, 0, w, 60);
    ctx.fillStyle = '#FFF';
    ctx.font = 'bold 24px sans-serif';
    ctx.fillText('🎬 IN-FLIGHT ENTERTAINMENT · CINEMA HD', 30, 40);

    // Movie Poster Placeholder
    ctx.fillStyle = '#1E293B';
    ctx.fillRect(60, 100, 340, 460);
    ctx.fillStyle = '#F8FAFC';
    ctx.font = 'bold 32px sans-serif';
    ctx.fillText('TOP GUN: MAVERICK', 440, 160);
    ctx.font = '22px sans-serif';
    ctx.fillStyle = '#94A3B8';
    ctx.fillText('2022 · 액션/드라마 · 130분 · 한국어 자막', 440, 205);
    ctx.fillStyle = '#CBD5E1';
    ctx.font = '20px sans-serif';
    ctx.fillText('최고의 파일럿 매버릭과 젊은 팀원들의 한계를 넘는 비행.', 440, 260);

    // Play Button
    ctx.fillStyle = '#FBBF24';
    ctx.beginPath();
    ctx.arc(600, 400, 48, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = '#000';
    ctx.font = 'bold 36px sans-serif';
    ctx.fillText('▶', 588, 412);
    ctx.fillStyle = '#FBBF24';
    ctx.font = 'bold 22px sans-serif';
    ctx.fillText('터치하여 재생 (HD)', 670, 408);
  }

  if (ifeTexture) ifeTexture.needsUpdate = true;
}

function buildSeatedCabinObjects() {
  // 1. Group for Front Seat Back
  seatBackGroup = new THREE.Group();

  // Seat Back Body (고급 네이비 패브릭)
  const backGeo = new THREE.BoxGeometry(0.52, 0.72, 0.12);
  const backMat = new THREE.MeshStandardMaterial({ color: 0x1E293B, roughness: 0.85, metalness: 0.1 });
  const backMesh = new THREE.Mesh(backGeo, backMat);
  backMesh.position.set(0, 1.16, 0);
  seatBackGroup.add(backMesh);

  // Headrest Cushion
  const headGeo = new THREE.BoxGeometry(0.38, 0.20, 0.14);
  const headMat = new THREE.MeshStandardMaterial({ color: 0x0F172A, roughness: 0.9 });
  const headMesh = new THREE.Mesh(headGeo, headMat);
  headMesh.position.set(0, 1.54, 0);
  seatBackGroup.add(headMesh);

  // IFE Touch Monitor Frame & Screen
  const ifeFrameGeo = new THREE.BoxGeometry(0.32, 0.22, 0.02);
  const ifeFrameMat = new THREE.MeshStandardMaterial({ color: 0x020617, roughness: 0.3, metalness: 0.8 });
  const ifeFrame = new THREE.Mesh(ifeFrameGeo, ifeFrameMat);
  ifeFrame.position.set(0, 1.28, 0.065);
  seatBackGroup.add(ifeFrame);

  // IFE Screen with dynamic canvas
  const ifeTex = createIfeCanvasTexture();
  const ifeScreenGeo = new THREE.PlaneGeometry(0.30, 0.20);
  const ifeScreenMat = new THREE.MeshBasicMaterial({ map: ifeTex });
  ifeScreenMesh = new THREE.Mesh(ifeScreenGeo, ifeScreenMat);
  ifeScreenMesh.position.set(0, 1.28, 0.076);
  seatBackGroup.add(ifeScreenMesh);

  // Folding Tray Table
  const trayGeo = new THREE.BoxGeometry(0.44, 0.025, 0.28);
  const trayMat = new THREE.MeshStandardMaterial({ color: 0x334155, roughness: 0.6, metalness: 0.2 });
  trayTableMesh = new THREE.Mesh(trayGeo, trayMat);
  // Default folded position
  trayTableMesh.position.set(0, 0.94, 0.065);
  seatBackGroup.add(trayTableMesh);

  // Safety Magazine Pocket & Lower Seatback
  const pocketGeo = new THREE.BoxGeometry(0.44, 0.28, 0.06);
  const pocketMat = new THREE.MeshStandardMaterial({ color: 0x0F172A, roughness: 0.95 });
  const pocketMesh = new THREE.Mesh(pocketGeo, pocketMat);
  pocketMesh.position.set(0, 0.68, 0.04);
  seatBackGroup.add(pocketMesh);

  // Legroom Floor Outlet (110V & USB)
  const outletGeo = new THREE.BoxGeometry(0.12, 0.06, 0.04);
  const outletMat = new THREE.MeshStandardMaterial({ color: 0x475569, metalness: 0.5 });
  const outletMesh = new THREE.Mesh(outletGeo, outletMat);
  outletMesh.position.set(0, 0.40, 0.02);
  seatBackGroup.add(outletMesh);

  vrScene.add(seatBackGroup);

  // 2. Armrests at my seat (좌우 팔걸이)
  armrestsGroup = new THREE.Group();
  const armGeo = new THREE.BoxGeometry(0.06, 0.18, 0.46);
  const armMat = new THREE.MeshStandardMaterial({ color: 0x1E293B, roughness: 0.7 });

  const armL = new THREE.Mesh(armGeo, armMat);
  armL.position.set(-0.28, 0.78, -0.05);
  armrestsGroup.add(armL);

  const armR = new THREE.Mesh(armGeo, armMat);
  armR.position.set(0.28, 0.78, -0.05);
  armrestsGroup.add(armR);

  vrScene.add(armrestsGroup);

  // 3. Aircraft Window Wall (창가석 옆 창문 & 구름 하늘 뷰)
  windowWallGroup = new THREE.Group();
  const wallGeo = new THREE.BoxGeometry(0.05, 1.8, 1.6);
  const wallMat = new THREE.MeshStandardMaterial({ color: 0xF1F5F9, roughness: 0.9 });
  const wallMesh = new THREE.Mesh(wallGeo, wallMat);
  wallMesh.position.set(-0.52, 1.15, -0.2);
  windowWallGroup.add(wallMesh);

  // Window Hole & Outer Sky Canvas
  const skyCanvas = document.createElement('canvas');
  skyCanvas.width = 512; skyCanvas.height = 512;
  const sCtx = skyCanvas.getContext('2d');
  // Gradient sky & clouds
  const grd = sCtx.createLinearGradient(0, 0, 0, 512);
  grd.addColorStop(0, '#0284C7');
  grd.addColorStop(0.5, '#38BDF8');
  grd.addColorStop(1, '#E0F2FE');
  sCtx.fillStyle = grd;
  sCtx.fillRect(0, 0, 512, 512);
  // Fluffy clouds
  sCtx.fillStyle = 'rgba(255, 255, 255, 0.85)';
  for (let i = 0; i < 6; i++) {
    sCtx.beginPath();
    sCtx.arc(100 + i * 70, 360 + (i % 2) * 30, 60, 0, Math.PI * 2);
    sCtx.fill();
  }
  const skyTex = new THREE.CanvasTexture(skyCanvas);
  skyTex.encoding = THREE.sRGBEncoding;

  const skyGeo = new THREE.PlaneGeometry(0.36, 0.52);
  const skyMat = new THREE.MeshBasicMaterial({ map: skyTex });

  // Window 1
  const win1 = new THREE.Mesh(skyGeo, skyMat);
  win1.position.set(-0.50, 1.25, -0.35);
  win1.rotation.y = Math.PI / 2;
  windowWallGroup.add(win1);

  // Window 2
  const win2 = new THREE.Mesh(skyGeo, skyMat);
  win2.position.set(-0.50, 1.25, 0.25);
  win2.rotation.y = Math.PI / 2;
  windowWallGroup.add(win2);

  vrScene.add(windowWallGroup);
}

function initVrEngine() {
  const container = document.getElementById('vr-canvas-container');
  vrScene = new THREE.Scene();
  vrCamera = new THREE.PerspectiveCamera(vrFov, window.innerWidth / window.innerHeight, 0.05, 1000);
  // 실제 탑승자 앉은 키 눈높이 1.16m
  vrCamera.position.set(0, 1.16, 0);

  vrRenderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
  vrRenderer.setSize(window.innerWidth, window.innerHeight);
  vrRenderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  vrRenderer.outputEncoding = THREE.sRGBEncoding;
  vrRenderer.toneMapping = THREE.ACESFilmicToneMapping;
  vrRenderer.toneMappingExposure = 1.35;
  container.appendChild(vrRenderer.domElement);

  // Lighting
  const ambLight = new THREE.AmbientLight(0xFFFFFF, 0.95);
  vrScene.add(ambLight);
  const dirLight = new THREE.DirectionalLight(0xFFFBEB, 0.9);
  dirLight.position.set(1, 3, 2);
  vrScene.add(dirLight);

  // 360 Cabin Sphere (Background)
  const geo = new THREE.SphereGeometry(45, 60, 40);
  const mat = new THREE.MeshBasicMaterial({ side: THREE.BackSide, color: 0xFFFFFF });
  vrSphere = new THREE.Mesh(geo, mat);
  vrScene.add(vrSphere);

  // Build Real Seated Passenger Cabin Models
  buildSeatedCabinObjects();

  // Resize
  window.addEventListener('resize', () => {
    if (!vrRenderer || !vrCamera) return;
    vrCamera.aspect = window.innerWidth / window.innerHeight;
    vrCamera.updateProjectionMatrix();
    vrRenderer.setSize(window.innerWidth, window.innerHeight);
  });

  // Mouse Drag
  container.addEventListener('mousedown', (e) => {
    isVrDragging = true;
    vrStartX = e.clientX;
    vrStartY = e.clientY;
  });
  window.addEventListener('mousemove', (e) => {
    if (!isVrDragging) return;
    const dx = e.clientX - vrStartX;
    const dy = e.clientY - vrStartY;
    vrStartX = e.clientX;
    vrStartY = e.clientY;
    vrYaw += dx * 0.0035;
    vrPitch = Math.max(-Math.PI * 0.44, Math.min(Math.PI * 0.44, vrPitch + dy * 0.0035));
  });
  window.addEventListener('mouseup', () => { isVrDragging = false; });

  // Touch Drag, Pinch-to-Zoom & Double-Tap View Reset
  let pinchStartDist = 0, lastTapTs = 0;
  container.addEventListener('touchstart', (e) => {
    if (e.touches.length === 1) {
      const now = Date.now();
      if (now - lastTapTs < 280) {
        vrYaw = 0; vrPitch = -0.05; vrFov = 75;
        vrCamera.fov = vrFov;
        vrCamera.updateProjectionMatrix();
      }
      lastTapTs = now;
      isVrDragging = true;
      vrStartX = e.touches[0].clientX;
      vrStartY = e.touches[0].clientY;
    } else if (e.touches.length === 2) {
      isVrDragging = false;
      pinchStartDist = Math.hypot(
        e.touches[0].clientX - e.touches[1].clientX,
        e.touches[0].clientY - e.touches[1].clientY
      );
    }
  });
  window.addEventListener('touchmove', (e) => {
    if (e.touches.length === 2 && pinchStartDist > 0) {
      e.preventDefault();
      const d = Math.hypot(
        e.touches[0].clientX - e.touches[1].clientX,
        e.touches[0].clientY - e.touches[1].clientY
      );
      vrFov = Math.max(40, Math.min(92, vrFov + (pinchStartDist - d) * 0.12));
      pinchStartDist = d;
      vrCamera.fov = vrFov;
      vrCamera.updateProjectionMatrix();
      return;
    }
    if (!isVrDragging || e.touches.length !== 1) return;
    const dx = e.touches[0].clientX - vrStartX;
    const dy = e.touches[0].clientY - vrStartY;
    vrStartX = e.touches[0].clientX;
    vrStartY = e.touches[0].clientY;
    vrYaw += dx * 0.0035;
    vrPitch = Math.max(-Math.PI * 0.44, Math.min(Math.PI * 0.44, vrPitch + dy * 0.0035));
  }, { passive: false });
  window.addEventListener('touchend', () => { isVrDragging = false; pinchStartDist = 0; });

  container.addEventListener('dblclick', () => {
    vrYaw = 0; vrPitch = -0.05; vrFov = 75;
    vrCamera.fov = vrFov;
    vrCamera.updateProjectionMatrix();
  });

  // Wheel Zoom
  container.addEventListener('wheel', (e) => {
    e.preventDefault();
    vrFov = Math.max(50, Math.min(88, vrFov + e.deltaY * 0.04));
    vrCamera.fov = vrFov;
    vrCamera.updateProjectionMatrix();
  }, { passive: false });

  animateVr();
}

let isAutoRotating = false;

function toggleAutoRotate(forceState) {
  if (typeof forceState === 'boolean') {
    isAutoRotating = forceState;
  } else {
    isAutoRotating = !isAutoRotating;
  }
  const btn = document.getElementById('btn-vr-autorotate');
  const icon = document.getElementById('ar-icon');
  const text = document.getElementById('ar-text');
  if (btn && icon && text) {
    if (isAutoRotating) {
      btn.style.background = '#2563EB';
      btn.style.borderColor = '#60A5FA';
      icon.textContent = '⏸';
      text.textContent = '3D 영상 회전 중 (정지)';
    } else {
      btn.style.background = 'var(--gold)';
      btn.style.borderColor = 'var(--gold)';
      icon.textContent = '▶';
      text.textContent = '3D 영상 자동회전';
    }
  }
}

function animateVr() {
  requestAnimationFrame(animateVr);
  if (!document.getElementById('vr-overlay').classList.contains('active')) return;

  // 3D 영상 자동 회전 (부드러운 시네마틱 360 파노라마 패닝)
  if (isAutoRotating && !isVrDragging) {
    vrYaw += 0.0022;
  }

  // Camera look target (정면은 -Z 방향)
  const target = new THREE.Vector3(
    vrCamera.position.x - Math.sin(vrYaw) * Math.cos(vrPitch) * 10,
    vrCamera.position.y + Math.sin(vrPitch) * 10,
    vrCamera.position.z - Math.cos(vrYaw) * Math.cos(vrPitch) * 10
  );
  vrCamera.lookAt(target);
  vrRenderer.render(vrScene, vrCamera);

  // Fade hotspots when looking towards back/rear
  const cosYaw = Math.cos(vrYaw);
  const hsLayer = document.getElementById('vr-hotspots-layer');
  if (hsLayer && amenitiesVisible) {
    if (cosYaw > 0.2) {
      hsLayer.style.opacity = '1';
      hsLayer.style.pointerEvents = 'auto';
    } else {
      hsLayer.style.opacity = '0.05';
      hsLayer.style.pointerEvents = 'none';
    }
  }
}

function toggleTrayTable() {
  isTrayOpen = !isTrayOpen;
  if (!trayTableMesh) return;
  if (isTrayOpen) {
    // Unfold tray down flat towards passenger
    trayTableMesh.position.set(0, 0.86, 0.16);
    trayTableMesh.rotation.x = 0;
    document.getElementById('btn-tray-toggle').textContent = '🍽️ 트레이 접기 (Fold)';
  } else {
    // Fold tray upright against seatback
    trayTableMesh.position.set(0, 0.94, 0.065);
    trayTableMesh.rotation.x = 0;
    document.getElementById('btn-tray-toggle').textContent = '🍽️ 트레이 펴기 (Unfold)';
  }
}

function toggleIfeMode() {
  ifeMode = (ifeMode === 'map') ? 'movie' : 'map';
  updateIfeCanvas();
  document.getElementById('btn-ife-toggle').textContent = (ifeMode === 'map') ? '🎬 IFE 영화 전환' : '✈️ IFE 비행맵 전환';
}

function openVrForSeat(seat) {
  selectedSeatObj = seat;
  const overlay = document.getElementById('vr-overlay');
  overlay.classList.add('active');

  // 현재 선택된 항공기의 실제 클래스 데이터 연동 (기종별 정합성 100% 보장)
  const curFleet = FLEET_DATA[currentAcKey];
  const curClassData = curFleet.classes.find(c => c.key === seat.classKey) || curFleet.classes[0];
  const classDisplayName = curClassData.name;
  const classSubInfo = `${curClassData.pitch} · ${curClassData.recline} (${curClassData.platform})`;

  let pitchMeters = 0.79;
  if (seat.classKey === 'first') pitchMeters = 1.62;
  else if (seat.classKey === 'business') pitchMeters = 1.52;
  else if (seat.classKey === 'peco') pitchMeters = 0.97;
  else if (seat.classKey === 'mextra') pitchMeters = seat.isExit ? 1.05 : 0.91;
  else pitchMeters = 0.79;

  const seatType = seat.isExit ? '비상구석' : (seat.isWindow ? '창가석' : (seat.isAisle ? '통로석' : '중간석'));
  const wingInfo = getWingViewInfo(currentAcKey, seat.row, seat.isWindow, seat.isMissingWin);
  
  // 에게안 A320neo 비즈니스 중간석 블록(테이블) 특수 안내
  if (currentAcKey === 'A3_A20N' && seat.classKey === 'business' && (seat.col === 'B' || seat.col === 'E')) {
    document.getElementById('vr-seat-code').textContent = `${seat.code} · 유러피언 비즈니스 테이블 트레이`;
    document.getElementById('vr-seat-class').textContent = '중간석 블록 & 전용 칵테일 테이블 장착석 (실사 확인)';
  } else {
    document.getElementById('vr-seat-code').textContent = `${seat.code} · ${classDisplayName}`;
    document.getElementById('vr-seat-class').textContent = `${classSubInfo} · ${seatType}${wingInfo ? ' · ' + wingInfo.badge : ''}`;
  }

  // 2D -> 360 VR 부드러운 카메라 줌인 트랜지션
  if (vrCamera) {
    const startFov = 88, endFov = 75, t0 = performance.now();
    (function zoomStep(now) {
      const p = Math.min(1, (now - t0) / 320);
      const ease = 1 - Math.pow(1 - p, 3);
      vrFov = startFov + (endFov - startFov) * ease;
      vrCamera.fov = vrFov;
      vrCamera.updateProjectionMatrix();
      if (p < 1) requestAnimationFrame(zoomStep);
    })(t0);
  }

  // 1인칭 탑승 시뮬레이터 / 3D 아바타 다이렉트 링크 동적 연동
  const simPitch = (seat.classKey === 'first' || seat.classKey === 'business') ? 60 : ((seat.classKey === 'peco' || seat.classKey === 'mextra') ? 36 : 31);
  const simBtn = document.getElementById('vr-sim-direct-btn');
  if (simBtn) {
    if (currentAcKey === 'KE_B77W') {
      simBtn.href = `/walkthrough?seat=${encodeURIComponent(seat.code)}`;
      simBtn.innerHTML = `🚶 [${escapeHtml(seat.code)} ${escapeHtml(classDisplayName)}] 3D 아바타 기내 착석 ▶`;
    } else {
      simBtn.href = `/simulator?pitch=${simPitch}&seat=${encodeURIComponent(seat.code)}&class=${encodeURIComponent(seat.classKey)}`;
      simBtn.innerHTML = `🚀 [${escapeHtml(seat.code)} ${escapeHtml(classDisplayName)}] 1인칭 시뮬레이터 착석 ▶`;
    }
  }

  // 360 실사 로드뷰에서는 실사 사진을 가리지 않도록 3D 박스들을 완벽히 숨김
  if (seatBackGroup) seatBackGroup.visible = false;
  if (windowWallGroup) windowWallGroup.visible = false;

  // 중앙 핫스팟 태그
  const hsCenter = document.getElementById('hotspot-center-tag');
  if (hsCenter) {
    hsCenter.style.display = 'flex';
    document.getElementById('hs-seat-label').textContent = `${seat.code} (${classDisplayName})`;
  }

  // Update Neighbor Seat Buttons
  const currIdx = allSeatList.findIndex(s => s.code === seat.code);
  const prevSeat = allSeatList[(currIdx - 1 + allSeatList.length) % allSeatList.length];
  const nextSeat = allSeatList[(currIdx + 1) % allSeatList.length];
  document.getElementById('prev-seat-lbl').textContent = prevSeat ? prevSeat.code : '';
  document.getElementById('next-seat-lbl').textContent = nextSeat ? nextSeat.code : '';

  // Background 360 Texture (항공사 · 기종 · 클래스별 전용 이미지 1:1 매핑)
  const texUrl = getSeatVrTextureUrl(currentAcKey, seat.classKey);
  loadVrTexture(texUrl);

  // Reset Camera Angle to Front IFE
  setVrCameraAngle('front');
  updateHotspotsPositions(seat);
}

const SEAT_VR_TEXTURE_MAP = {
  A3_A20N: { business: '/static/seat_refs/aegean_a320neo_real.jpg', eco: '/static/seat_refs/a3_a20n_economy.jpg' },
  SK_A320: { peco: '/static/seat_refs/sk_a320_cabin.jpg', eco: '/static/seat_refs/sk_a320_cabin.jpg' },
  KE_B77W: { first: '/static/seat_refs/ke_first_kosmo.jpg', business: '/static/seat_refs/ke_prestige_20.jpg', eco: '/static/seat_refs/ke_economy_cabin.jpg' },
  KE_B78X: { business: '/static/seat_refs/ke_prestige_20.jpg', eco: '/static/seat_refs/ke_economy_cabin.jpg' },
  AA_B77W: { first: '/static/seat_refs/biz_360.jpg', business: '/static/seat_refs/biz_360.jpg', peco: '/static/seat_refs/widebody_peco_cabin.jpg', mextra: '/static/seat_refs/aft_cabin_360.jpg', eco: '/static/seat_refs/aft_cabin_360.jpg' },
  OZ_A388: { business: '/static/seat_refs/oz_a388_smartium.jpg', eco: '/static/seat_refs/cabin_real_widebody.jpg' },
  '7C_B738': {
    id: '7C_B738',
    airline: '제주항공 (Jeju Air)',
    aircraft: 'Boeing 737-800 (189석 단일 클래스)',
    total: 189,
    classes: [
      { name: '앞좌석 · 비상구석 (Extra)', key: 'mextra', color: '#065F46', count: 18, pitch: '86~97 cm (34~38")', width: '43 cm (17")', recline: '7 cm', platform: '1~2열 앞좌석 및 15~16열 비상구 광폭 레그룸' },
      { name: '일반석 (Economy 3-3)', key: 'eco', color: '#1F2937', count: 171, pitch: '74~76 cm (29~30")', width: '43 cm (17")', recline: '5 cm', platform: '단거리 고밀도 3-3 슬림라인 가죽 시트' }
    ],
    gallery: [
      { badge: 'ECONOMY 3-3', title: 'B737-800 3-3 객실', url: '/static/seat_refs/a3_a20n_economy.jpg' },
      { badge: 'CABIN 360°', title: '전방 엔트리 & 도어 360°', url: '/static/seat_refs/fwd_entry_360.jpg' }
    ],
    rows: [
      { type: 'cabin_header', label: 'FRONT EXTRA / ECONOMY (3-3) · 189석' },
      { row: 1, classKey: 'mextra', isExit: true, layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 2, classKey: 'mextra', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      ...Array.from({length: 12}, (_, i) => ({ row: i + 3, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] })),
      { type: 'wing_start', label: 'MAIN WING / OVERWING EXIT' },
      { row: 15, classKey: 'mextra', isExit: true, layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { row: 16, classKey: 'mextra', isExit: true, layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] },
      { type: 'wing_end', label: 'MAIN WING REAR' },
      ...Array.from({length: 15}, (_, i) => ({ row: i + 17, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F'] })),
      { row: 32, classKey: 'eco', layout: [null, null, null, null, 'D', 'E', 'F'] },
      { type: 'divider', label: 'REAR GALLEY & LAVATORIES' }
    ]
  },
  TW_A333: {
    id: 'TW_A333',
    airline: "티웨이항공 (T'way Air)",
    aircraft: 'Airbus A330-300 (347석 중장거리)',
    total: 347,
    classes: [
      { name: '비즈니스 세이버', key: 'business', color: '#1E3A8A', count: 12, pitch: '150 cm (59")', width: '51 cm (20")', recline: '165° 플랫베드', platform: '2-2-2 앵글드 플랫 · 인천-시드니/유럽 노선' },
      { name: '이코노미 클래스', key: 'eco', color: '#1F2937', count: 335, pitch: '81 cm (32")', width: '44 cm (17.5")', recline: '15 cm', platform: '2-4-2 커플 친화 배열 · USB 충전 포트' }
    ],
    gallery: [
      { badge: 'BUSINESS', title: '비즈니스 세이버 2-2-2', url: '/static/seat_refs/oz_a388_smartium.jpg' },
      { badge: 'ECONOMY 2-4-2', title: 'A330 광폭 객실 360°', url: '/static/seat_refs/aft_cabin_360.jpg' }
    ],
    rows: [
      { type: 'cabin_header', label: 'BUSINESS SAVER (2-2-2) · 12석' },
      { row: 1, classKey: 'business', layout: ['A', 'B', null, 'D', 'E', null, 'G', 'H'] },
      { row: 2, classKey: 'business', layout: ['A', 'B', null, 'D', 'E', null, 'G', 'H'] },
      { type: 'divider', label: 'EXIT DOOR 2 & GALLEY' },
      { type: 'cabin_header', label: 'ECONOMY (2-4-2) · 335석' },
      { row: 10, classKey: 'eco', isExit: true, layout: ['A', 'B', null, 'C', 'D', 'E', 'F', null, 'G', 'H'] },
      ...Array.from({length: 10}, (_, i) => ({ row: i + 11, classKey: 'eco', layout: ['A', 'B', null, 'C', 'D', 'E', 'F', null, 'G', 'H'] })),
      { type: 'wing_start', label: 'MAIN WING FRONT' },
      ...Array.from({length: 12}, (_, i) => ({ row: i + 21, classKey: 'eco', layout: ['A', 'B', null, 'C', 'D', 'E', 'F', null, 'G', 'H'] })),
      { type: 'wing_end', label: 'MAIN WING REAR' },
      { row: 33, classKey: 'eco', isExit: true, layout: ['A', 'B', null, 'C', 'D', 'E', 'F', null, 'G', 'H'] },
      ...Array.from({length: 10}, (_, i) => ({ row: i + 34, classKey: 'eco', layout: ['A', 'B', null, 'C', 'D', 'E', 'F', null, 'G', 'H'] })),
    ]
  },
  LJ_B772: {
    id: 'LJ_B772',
    airline: '진에어 (Jin Air)',
    aircraft: 'Boeing 777-200ER (393석 지니플러스)',
    total: 393,
    classes: [
      { name: '지니플러스 (JINI PLUS)', key: 'peco', color: '#581C87', count: 48, pitch: '91 cm (36")', width: '46 cm (18")', recline: '15 cm', platform: '3-3-3 앞좌석 대비 +15cm 여유 피치' },
      { name: '일반석 (Economy 3-4-3)', key: 'eco', color: '#1F2937', count: 345, pitch: '79~81 cm (31~32")', width: '43 cm (17")', recline: '12 cm', platform: '3-4-3 광동체 대량 수송 배열' }
    ],
    gallery: [
      { badge: 'JINI PLUS', title: '지니플러스 36" 레그룸', url: '/static/seat_refs/widebody_peco_cabin.jpg' },
      { badge: 'ECONOMY', title: 'B777-200ER 메인 캐빈 360°', url: '/static/seat_refs/aft_cabin_360.jpg' }
    ],
    rows: [
      { type: 'cabin_header', label: 'JINI PLUS (3-3-3 · 36" PITCH) · 48석' },
      { row: 30, classKey: 'peco', isExit: true, layout: ['A', 'B', 'C', null, 'D', 'E', 'F', null, 'G', 'H', 'J'] },
      ...Array.from({length: 4}, (_, i) => ({ row: i + 31, classKey: 'peco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', null, 'G', 'H', 'J'] })),
      { type: 'divider', label: 'EXIT DOOR 3 & LAVATORY' },
      { type: 'cabin_header', label: 'ECONOMY CLASS (3-4-3) · 345석' },
      { row: 36, classKey: 'eco', isExit: true, layout: ['A', 'B', 'C', null, 'D', 'E', 'F', 'G', null, 'H', 'J', 'K'] },
      ...Array.from({length: 12}, (_, i) => ({ row: i + 37, classKey: 'eco', layout: ['A', 'B', 'C', null, 'D', 'E', 'F', 'G', null, 'H', 'J', 'K'] })),
    ]
  },
  QR_B77W: { business: '/static/seat_refs/qr_qsuite_biz.jpg', eco: '/static/seat_refs/aft_cabin_360.jpg' },
  EY_B789: { business: '/static/seat_refs/ey_b789_studio.jpg', eco: '/static/seat_refs/aft_cabin_360.jpg' },
  EK_A388: { first: '/static/seat_refs/ek_a380_first.jpg', business: '/static/seat_refs/biz_360.jpg', eco: '/static/seat_refs/cabin_real_widebody.jpg' },
  SQ_A359: { business: '/static/seat_refs/sq_a359_biz.jpg', peco: '/static/seat_refs/widebody_peco_cabin.jpg', eco: '/static/seat_refs/aft_cabin_360.jpg' },
  DL_A359: { business: '/static/seat_refs/dl_a359_deltaone.jpg', peco: '/static/seat_refs/widebody_peco_cabin.jpg', eco: '/static/seat_refs/aft_cabin_360.jpg' },
  '7C_B738': { mextra: '/static/seat_refs/a3_a20n_economy.jpg', eco: '/static/seat_refs/a3_a20n_economy.jpg' },
  TW_A333: { business: '/static/seat_refs/oz_a388_smartium.jpg', eco: '/static/seat_refs/aft_cabin_360.jpg' },
  LJ_B772: { peco: '/static/seat_refs/widebody_peco_cabin.jpg', eco: '/static/seat_refs/aft_cabin_360.jpg' },
};

function getSeatVrTextureUrl(acKey, classKey) {
  const acMap = SEAT_VR_TEXTURE_MAP[acKey];
  if (acMap && acMap[classKey]) return acMap[classKey];
  return (classKey === 'first' || classKey === 'business')
    ? '/static/seat_refs/biz_360.jpg'
    : '/static/seat_refs/aft_cabin_360.jpg';
}

function scrollToCabinClass(classKey) {
  const target = document.querySelector(`.seat-btn.${classKey}`);
  if (target) {
    target.scrollIntoView({ behavior: 'smooth', block: 'center' });
  }
}

function loadVrTexture(url) {
  const canvasWrap = document.getElementById('vr-canvas-container');
  const flatStage = document.getElementById('vr-flat-stage');
  const flatImg = document.getElementById('vr-flat-img');
  const is360 = url.includes('_360.');

  if (!is360 && flatStage && flatImg && canvasWrap) {
    // 16:9 단면 고화질 이미지는 왜곡 없는 실사 스테이지로 분기
    canvasWrap.style.display = 'none';
    flatStage.style.display = 'flex';
    flatImg.src = url;
    flatImg.style.filter = isVrNightMood ? 'brightness(0.65) hue-rotate(10deg)' : 'none';
    return;
  }

  if (flatStage && canvasWrap) {
    flatStage.style.display = 'none';
    canvasWrap.style.display = 'block';
  }
  texLoader.load(
    url,
    (tex) => {
      tex.encoding = THREE.sRGBEncoding;
      vrSphere.material.color.setHex(isVrNightMood ? 0x93C5FD : 0xFFFFFF);
      vrSphere.material.map = tex;
      vrSphere.material.needsUpdate = true;
    },
    undefined,
    (err) => {
      console.warn('360 texture load failed:', url, err);
    }
  );
}

function updateHotspotsPositions(seat) {
  if (!seat) return;
  const curFleet = FLEET_DATA[currentAcKey];
  const curClassData = curFleet.classes.find(c => c.key === seat.classKey) || curFleet.classes[0];
  const legLbl = document.getElementById('hs-legroom-lbl');
  if (legLbl) {
    legLbl.textContent = `📐 레그룸 ${curClassData.pitch}`;
  }
  const winHs = document.getElementById('hs-window');
  if (winHs) {
    const wingInfo = getWingViewInfo(currentAcKey, seat.row, seat.isWindow, seat.isMissingWin);
    winHs.innerHTML = seat.isMissingWin
      ? '<span>🧱 창문 없음 (벽면)</span>'
      : (wingInfo ? `<span>${wingInfo.badge}</span>` : '<span>🪟 창문 정면 뷰</span>');
  }
  const trayHs = document.getElementById('hs-tray');
  if (trayHs) {
    const isAegeanTable = (currentAcKey === 'A3_A20N' && seat.classKey === 'business' && (seat.col === 'B' || seat.col === 'E'));
    trayHs.innerHTML = isAegeanTable
      ? '<span>🍸 전용 칵테일 테이블</span>'
      : '<span>🥤 컵홀더 & 트레이</span>';
  }
}

function setVrCameraAngle(angle) {
  if (angle === 'front') {
    vrYaw = 0; vrPitch = -0.05; // 정면 앞좌석 IFE 모니터 응시
  } else if (angle === 'window') {
    const isRightSide = selectedSeatObj && ['F', 'J', 'K', 'L'].includes(selectedSeatObj.col);
    vrYaw = isRightSide ? -Math.PI / 2 : Math.PI / 2;
    vrPitch = 0.05; // 옆 창문 & 하늘
  } else if (angle === 'legroom') {
    vrYaw = 0; vrPitch = -0.55; // 아래 무릎 레그룸 & 트레이
  } else if (angle === 'bed') {
    vrYaw = 0; vrPitch = 0.45; // 천장 오버헤드 빈 & 독서등
  }
}

function switchVrZone(zone) {
  let url = '/static/seat_refs/aft_cabin_360.jpg';
  let title = '메인 캐빈 / 이코노미';
  if (zone === 'biz') { url = '/static/seat_refs/biz_360.jpg'; title = '비즈니스 클래스 (전방 360°)'; }
  else if (zone === 'fwd') { url = '/static/seat_refs/fwd_entry_360.jpg'; title = '전방 엔트리 & 메인 도어 360°'; }
  else if (zone === 'galley') { url = '/static/seat_refs/galley_360.jpg'; title = '비상구 & 승무원 갤리 360°'; }
  else if (zone === 'lav') { url = '/static/seat_refs/lavatory_inside_360.jpg'; title = '기내 화장실 내부 360°'; }

  loadVrTexture(url);

  if (seatBackGroup) seatBackGroup.visible = false;
  if (windowWallGroup) windowWallGroup.visible = false;

  document.getElementById('vr-seat-code').textContent = 'ZONE VIEW';
  document.getElementById('vr-seat-class').textContent = `${title} · 360° 실사 로드뷰`;
  const hsCenter = document.getElementById('hotspot-center-tag');
  if (hsCenter) hsCenter.style.display = 'none';

  toggleZoneMenu(false);
}


function toggleZoneMenu(forceState) {
  const menu = document.getElementById('vr-zone-menu');
  if (!menu) return;
  if (typeof forceState === 'boolean') {
    menu.classList.toggle('open', forceState);
  } else {
    menu.classList.toggle('open');
  }
}

function openVrOverlayForUrl(url, title) {
  const overlay = document.getElementById('vr-overlay');
  overlay.classList.add('active');
  document.getElementById('vr-seat-code').textContent = title;
  document.getElementById('vr-seat-class').textContent = '360° 파노라마 기내 뷰';
  document.getElementById('hs-seat-label').textContent = title;

  loadVrTexture(url);
  setVrCameraAngle('front');
}

function closeVrOverlay() {
  document.getElementById('vr-overlay').classList.remove('active');
  toggleAutoRotate(false);
  closeAmenityDetail();
  toggleZoneMenu(false);
}

function navigateSeat(dir) {
  if (!selectedSeatObj) return;
  const currIdx = allSeatList.findIndex(s => s.code === selectedSeatObj.code);
  const nextIdx = (currIdx + dir + allSeatList.length) % allSeatList.length;
  onSeatClick(allSeatList[nextIdx]);
}

function toggleAmenitiesHotspots() {
  amenitiesVisible = !amenitiesVisible;
  const layer = document.getElementById('vr-hotspots-layer');
  layer.style.display = amenitiesVisible ? 'block' : 'none';
  document.getElementById('btn-amenity-toggle').textContent = amenitiesVisible ? '🏷️ 편의시설 핫스팟 ON' : '🏷️ 편의시설 핫스팟 OFF';
}

function openAmenityDetail(type) {
  const modal = document.getElementById('amenity-modal');
  const title = document.getElementById('amenity-modal-title');
  const body = document.getElementById('amenity-modal-body');

  const curFleet = FLEET_DATA[currentAcKey];
  const s = selectedSeatObj || { code: '30E', className: '이코노미', classKey: 'eco' };
  const curClassData = curFleet.classes.find(c => c.key === s.classKey) || curFleet.classes[0];

  if (type === 'power') {
    title.textContent = '⚡ 110V 유니버설 콘센트 & 고속 충전';
    body.innerHTML = `• <b>${s.code} ${curClassData.name}</b>: 좌석 하단에 전자기기 충전용 110V AC 유니버설 전원 콘센트 및 고속 USB 충전 포트가 완비되어 있습니다.<br>• 프리미엄/비즈니스 클래스는 개인 콘솔 수납함 내부에 독립 포트 탑재.`;
  } else if (type === 'tray') {
    title.textContent = '🥤 바이폴드 트레이 테이블 & 컵홀더';
    body.innerHTML = `• <b>${s.code} ${curClassData.name}</b>: 앞좌석 등받이에 일체형으로 설계된 2단계 접이식(Bi-fold) 식사/노트북 트레이 테이블입니다.<br>• 테이블을 접은 상태에서도 음료를 안전하게 거치할 수 있는 컵홀더 구비.`;
  } else if (type === 'window') {
    title.textContent = s.isMissingWin ? '🧱 창문 없는 벽면 좌석 (주의)' : '🪟 기내 창문 정렬 & 시야각';
    body.innerHTML = s.isMissingWin ?
      `<b style="color:#EF4444">경고:</b> ${s.code} 좌석은 기체 프레임 구조상 창문이 생략된 <b>벽면 가림열</b>입니다. 고개를 옆으로 돌려도 창문 대신 플라스틱 벽면만 보입니다.` :
      `• <b>${s.code} 좌석</b>: 창문이 승객 눈높이 정면에 정확히 정렬되어 있어 목을 꺾지 않고도 이착륙 및 38,000피트 구름 바다를 쾌적하게 감상할 수 있습니다.`;
  } else if (type === 'legroom') {
    title.textContent = '📐 좌석 피치 (Legroom) & 무릎 여유 공간';
    body.innerHTML = `• <b>${s.code} ${curClassData.name}</b>: 실측 좌석 피치는 <b>${curClassData.pitch}</b>이며 너비는 <b>${curClassData.width}</b>입니다.<br>• 리클라인: <b>${curClassData.recline}</b> (${curClassData.platform})<br>• 장시간 비행 시 다리와 무릎을 편안하게 뻗을 수 있는 공간을 제공합니다.`;
  }

  modal.style.display = 'flex';
}

function closeAmenityDetail() {
  document.getElementById('amenity-modal').style.display = 'none';
}

function searchGoogleAmenity() {
  const d = FLEET_DATA[currentAcKey];
  const s = selectedSeatObj || { code: 'Seat' };
  const q = `${d.airline} ${d.aircraft} ${s.code} ${s.className} seat review`;
  window.open(`https://www.google.com/search?tbm=isch&q=${encodeURIComponent(q)}`, '_blank');
}

// =========================================================================
// Home Directory, Search & AeroLOPA Variant Dots
// =========================================================================
const FLEET_META = {
  KE_B77W: { iata: 'KE', cat: 'kr', color: '#0F4C81', flights: 'KE081 KE082 KE011', variants: ['KE_B77W', 'KE_B78X'] },
  KE_B78X: { iata: 'KE', cat: 'kr', color: '#0F4C81', flights: 'KE703 KE704 KE907', variants: ['KE_B77W', 'KE_B78X'] },
  OZ_A388: { iata: 'OZ', cat: 'kr', color: '#B91C1C', flights: 'OZ201 OZ202 OZ541', variants: ['OZ_A388'] },
  '7C_B738': { iata: '7C', cat: 'kr', color: '#EA580C', flights: '7C101 7C1102 7C1402', variants: ['7C_B738'] },
  TW_A333: { iata: 'TW', cat: 'kr', color: '#DC2626', flights: 'TW501 TW401 TW201', variants: ['TW_A333'] },
  LJ_B772: { iata: 'LJ', cat: 'kr', color: '#65A30D', flights: 'LJ301 LJ201 LJ001', variants: ['LJ_B772'] },
  AA_B77W: { iata: 'AA', cat: 'global', color: '#1D4ED8', flights: 'AA280 AA281 AA100', variants: ['AA_B77W'] },
  QR_B77W: { iata: 'QR', cat: 'global', color: '#831843', flights: 'QR858 QR859 QR701', variants: ['QR_B77W'] },
  EY_B789: { iata: 'EY', cat: 'global', color: '#B45309', flights: 'EY856 EY857 EY011', variants: ['EY_B789'] },
  EK_A388: { iata: 'EK', cat: 'global', color: '#991B1B', flights: 'EK322 EK323 EK001', variants: ['EK_A388'] },
  SQ_A359: { iata: 'SQ', cat: 'global', color: '#1E3A8A', flights: 'SQ601 SQ609 SQ023', variants: ['SQ_A359'] },
  DL_A359: { iata: 'DL', cat: 'global', color: '#1E293B', flights: 'DL026 DL027 DL159', variants: ['DL_A359'] },
  A3_A20N: { iata: 'A3', cat: 'eu', color: '#0369A1', flights: 'A3601 A3602 A3801', variants: ['A3_A20N'] },
  SK_A320: { iata: 'SK', cat: 'eu', color: '#1D4ED8', flights: 'SK501 SK502 SK1415', variants: ['SK_A320'] },
};

let homeCat = 'all';

function showHomeView() {
  document.getElementById('home-view').style.display = 'block';
  document.getElementById('explorer-view').classList.remove('active');
  document.getElementById('nav-home').classList.add('active');
  document.getElementById('nav-explorer').classList.remove('active');
}

function showExplorerView() {
  document.getElementById('home-view').style.display = 'none';
  document.getElementById('explorer-view').classList.add('active');
  document.getElementById('nav-home').classList.remove('active');
  document.getElementById('nav-explorer').classList.add('active');
  renderVariantDots();
}

function openAircraftFromHome(key) {
  if (!FLEET_DATA[key]) return;
  currentAcKey = key;
  const sel = document.getElementById('ac-select');
  if (sel) sel.value = key;
  clearCompareSeats();
  renderPage();
  showExplorerView();
}

function setHomeCategory(cat) {
  homeCat = cat;
  document.querySelectorAll('.home-tabs .filter-chip[data-cat]').forEach(b => {
    b.classList.toggle('active', b.dataset.cat === cat);
  });
  renderHomeDirectory();
}

function filterHomeCards() {
  renderHomeDirectory();
}

function jumpFirstMatchedAircraft() {
  const firstCard = document.querySelector('#airline-cards-grid .airline-card');
  if (firstCard && firstCard.dataset.acKey) {
    openAircraftFromHome(firstCard.dataset.acKey);
  }
}

function renderHomeDirectory() {
  const grid = document.getElementById('airline-cards-grid');
  if (!grid) return;
  const q = (document.getElementById('home-search-input')?.value || '').trim().toLowerCase();
  const keys = Object.keys(FLEET_META).filter(k => {
    const d = FLEET_DATA[k];
    const m = FLEET_META[k];
    if (!d || !m) return false;
    if (homeCat !== 'all' && m.cat !== homeCat) return false;
    if (!q) return true;
    const hay = `${k} ${d.airline} ${d.aircraft} ${m.iata} ${m.flights} ${d.classes.map(c => c.name).join(' ')}`.toLowerCase();
    return hay.includes(q);
  });

  if (keys.length === 0) {
    grid.innerHTML = `<div style="grid-column:1/-1; text-align:center; padding:40px; color:#94A3B8; font-weight:700;">검색 결과가 없습니다. 다른 항공사·기종 또는 편명(예: KE081, Qsuite, B777)을 입력해 보세요.</div>`;
    return;
  }

  grid.innerHTML = keys.map(k => {
    const d = FLEET_DATA[k];
    const m = FLEET_META[k];
    const capSegs = d.classes.map(c => {
      const pct = ((c.count / d.total) * 100).toFixed(1);
      return `<div class="cap-seg" style="width:${pct}%; background:${escapeHtml(c.color)};" title="${escapeHtml(c.name)} ${c.count}석"></div>`;
    }).join('');
    const classPills = d.classes.slice(0, 3).map(c =>
      `<span style="font-size:11px; color:#CBD5E1; background:rgba(30,41,59,0.8); padding:3px 8px; border-radius:6px; border:1px solid rgba(148,163,184,0.2);">${escapeHtml(c.name.split('(')[0].trim())} · ${escapeHtml(c.pitch)}</span>`
    ).join('');
    return `
      <div class="airline-card" data-ac-key="${escapeHtml(k)}" onclick="openAircraftFromHome('${escapeHtml(k)}')">
        <div style="display:flex; align-items:center; justify-content:space-between; gap:12px;">
          <div style="display:flex; align-items:center; gap:12px;">
            <div class="iata-badge" style="background:${escapeHtml(m.color)};">${escapeHtml(m.iata)}</div>
            <div>
              <div style="font-weight:900; font-size:15px; color:#FFF;">${escapeHtml(d.airline)}</div>
              <div style="font-size:12.5px; color:#94A3B8; font-weight:700;">${escapeHtml(d.aircraft)}</div>
            </div>
          </div>
          <span class="total-seats-badge" style="padding:4px 11px; font-size:12px;">${d.total}석</span>
        </div>
        <div class="capacity-bar" style="margin:2px 0; height:8px;">${capSegs}</div>
        <div style="display:flex; gap:6px; flex-wrap:wrap;">${classPills}</div>
        <div style="display:flex; justify-content:space-between; align-items:center; font-size:12px; padding-top:4px; border-top:1px solid rgba(148,163,184,0.12);">
          <span style="color:#94A3B8;">주요 편명: <b style="color:#E2E8F0;">${escapeHtml(m.flights.split(' ')[0])}</b></span>
          <span style="color:#38BDF8; font-weight:900;">좌석배치도 보기 →</span>
        </div>
      </div>
    `;
  }).join('');
}

function renderVariantDots() {
  const d = FLEET_DATA[currentAcKey];
  const m = FLEET_META[currentAcKey];
  const bc = document.getElementById('breadcrumb-ac-name');
  if (bc && d) bc.textContent = `${d.airline} · ${d.aircraft}`;
  const dots = document.getElementById('variant-dots');
  if (!dots || !m) return;
  if (m.variants.length <= 1) {
    dots.innerHTML = `<span style="font-size:11px; color:#94A3B8;">단일 표준 기종 구성</span>`;
    return;
  }
  dots.innerHTML = `<span style="font-size:11px; color:#94A3B8; margin-right:4px;">기종 변형:</span>` + m.variants.map(vk => {
    const vd = FLEET_DATA[vk];
    const active = vk === currentAcKey ? 'active' : '';
    return `<button type="button" class="variant-dot ${active}" onclick="openAircraftFromHome('${escapeHtml(vk)}')">${escapeHtml(vd.aircraft.split('(')[0].trim())}</button>`;
  }).join('');
}

// =========================================================================
// Initialization
// =========================================================================
window.addEventListener('DOMContentLoaded', () => {
  renderHomeDirectory();
  renderPage();
  renderVariantDots();
  initVrEngine();
});
</script>
</body>
</html>
"""
