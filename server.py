"""Standalone 3D Aircraft Seat Map & Naver-Roadview Cabin Tour Server (for Antigravity & OCI)."""
import os
from pathlib import Path
import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from seat_map_page import render_seat_map_html

BASE = Path(__file__).resolve().parent
app = FastAPI(title="Aircraft Seat Map 3D & Roadview")
app.mount("/static", StaticFiles(directory=str(BASE / "static")), name="static")


@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault("Permissions-Policy", "geolocation=(), microphone=(), camera=(self)")
    response.headers.setdefault(
        "Content-Security-Policy",
        "default-src 'self'; "
        "script-src 'self' 'unsafe-inline' 'unsafe-eval' https://cdnjs.cloudflare.com https://cdn.tailwindcss.com; "
        "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
        "font-src 'self' https://cdn.jsdelivr.net data:; "
        "img-src 'self' data: blob:; "
        "media-src 'self' blob:; "
        "connect-src 'self' ws://localhost:3300 wss://localhost:3300;"
    )
    return response


@app.get("/health")
def health():
    return JSONResponse({"status": "ok", "service": "air-seat-3d", "version": "v1.8"})


@app.get("/", response_class=HTMLResponse)
@app.get("/seat-map", response_class=HTMLResponse)
def seat_map():
    return HTMLResponse(render_seat_map_html())


@app.get("/simulator", response_class=HTMLResponse)
@app.get("/seat-sim", response_class=HTMLResponse)
@app.get("/sim", response_class=HTMLResponse)
def seat_simulator():
    sim_file = BASE / "airplane_seat_simulator.html"
    if sim_file.exists():
        return HTMLResponse(sim_file.read_text(encoding="utf-8"))
    return HTMLResponse("<h1>시뮬레이터 파일을 찾을 수 없습니다.</h1>", status_code=404)


@app.get("/walkthrough", response_class=HTMLResponse)
@app.get("/walk", response_class=HTMLResponse)
def cabin_walkthrough_3d():
    wt_file = BASE / "walkthrough_3d.html"
    if wt_file.exists():
        return HTMLResponse(wt_file.read_text(encoding="utf-8"))
    return HTMLResponse("<h1>3D 아바타 탐험 파일을 찾을 수 없습니다.</h1>", status_code=404)


@app.get("/ar", response_class=HTMLResponse)
@app.get("/ar-seat", response_class=HTMLResponse)
def ar_seat_viewer():
    ar_file = BASE / "ar_seat_viewer.html"
    if ar_file.exists():
        return HTMLResponse(ar_file.read_text(encoding="utf-8"))
    return HTMLResponse("<h1>AR 좌석 뷰어 파일을 찾을 수 없습니다.</h1>", status_code=404)


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8300"))
    print(f"🛫 AIR-SEAT Server running on http://0.0.0.0:{port}")
    uvicorn.run("server:app", host="0.0.0.0", port=port, reload=False)
