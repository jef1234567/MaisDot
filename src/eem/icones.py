"""Icônes de l'appli EEM (eem/icons/) : insigne s'il existe dans src/eem/, sinon monogramme « EEM ».
À relancer quand l'insigne ou la charte change : python3 src/eem/icones.py (Playwright)"""
import pathlib, sys
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from eem_build import CHARTE, logo_uri

with sync_playwright() as pw:
    b = pw.chromium.launch()
    for name, size, k in [("icon-192", 192, .86), ("icon-512", 512, .86), ("icon-maskable-512", 512, .62), ("apple-touch-icon", 180, .8)]:
        p = b.new_page(viewport={"width": size, "height": size})
        p.set_content(f'<body style="margin:0;height:100vh;display:grid;place-items:center;background:{CHARTE["bandeau_debut"]}">'
                      f'<img src="{logo_uri()}" style="width:{size*k}px;height:{size*k}px;object-fit:contain">')
        p.wait_for_timeout(200)
        p.screenshot(path=str(ROOT / "eem" / "icons" / f"{name}.png"))
    b.close()
