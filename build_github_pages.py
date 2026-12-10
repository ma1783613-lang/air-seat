"""Build static GitHub Pages bundle into docs/ with relative paths."""
from pathlib import Path
import shutil
from seat_map_page import render_seat_map_html

BASE = Path(__file__).resolve().parent
DOCS = BASE / "docs"


def _rewrite_index_links(html: str) -> str:
    """Convert FastAPI root-relative routes to relative static file paths."""
    replacements = {
        '"/walkthrough': '"walkthrough_3d.html',
        "'/walkthrough": "'walkthrough_3d.html",
        "`/walkthrough": "`walkthrough_3d.html",
        '"/walk': '"walkthrough_3d.html',
        "'/walk": "'walkthrough_3d.html",
        '"/simulator': '"airplane_seat_simulator.html',
        "'/simulator": "'airplane_seat_simulator.html",
        "`/simulator": "`airplane_seat_simulator.html",
        '"/seat-sim': '"airplane_seat_simulator.html',
        "'/seat-sim": "'airplane_seat_simulator.html",
        '"/sim"': '"airplane_seat_simulator.html"',
        "'/sim'": "'airplane_seat_simulator.html'",
        '"/ar-seat': '"ar_seat_viewer.html',
        "'/ar-seat": "'ar_seat_viewer.html",
        '"/ar"': '"ar_seat_viewer.html"',
        "'/ar'": "'ar_seat_viewer.html'",
        '"/ar?': '"ar_seat_viewer.html?',
        "'/ar?": "'ar_seat_viewer.html?",
        '"/static/': '"static/',
        "'/static/": "'static/",
    }
    for old, new in replacements.items():
        html = html.replace(old, new)
    return html


def build() -> None:
    if DOCS.exists():
        shutil.rmtree(DOCS)
    DOCS.mkdir(parents=True, exist_ok=True)

    index_html = _rewrite_index_links(render_seat_map_html())
    (DOCS / "index.html").write_text(index_html, encoding="utf-8")

    for name in ("walkthrough_3d.html", "ar_seat_viewer.html", "airplane_seat_simulator.html"):
        src = BASE / name
        if src.exists():
            content = src.read_text(encoding="utf-8")
            content = content.replace('href="/"', 'href="index.html"').replace("href='/'", "href='index.html'")
            (DOCS / name).write_text(content, encoding="utf-8")

    static_src = BASE / "static"
    if static_src.exists():
        shutil.copytree(static_src, DOCS / "static")

    (DOCS / ".nojekyll").write_text("", encoding="utf-8")
    (DOCS / "CNAME").write_text("seat.bluekiss.net\n", encoding="utf-8")
    print(f"Built GitHub Pages bundle in {DOCS}")


if __name__ == "__main__":
    build()
