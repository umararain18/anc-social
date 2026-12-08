# Usage: python3 render.py input.html output.jpg  (1080x1080 JPEG)
import sys, pathlib
from playwright.sync_api import sync_playwright
src = pathlib.Path(sys.argv[1]).resolve(); out = sys.argv[2]
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 1080, 'height': 1080})
    pg.goto(src.as_uri()); pg.wait_for_timeout(300)
    pg.screenshot(path=out, type='jpeg', quality=92); b.close()
