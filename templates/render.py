# Usage: python3 render.py input.html output.jpg [width height]   (default 1080x1350, 4:5 portrait)
import sys, pathlib
from playwright.sync_api import sync_playwright
src = pathlib.Path(sys.argv[1]).resolve(); out = sys.argv[2]
w = int(sys.argv[3]) if len(sys.argv) > 3 else 1080
h = int(sys.argv[4]) if len(sys.argv) > 4 else 1350
with sync_playwright() as p:
    try: b = p.chromium.launch()
    except Exception: b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': w, 'height': h})
    pg.goto(src.as_uri()); pg.wait_for_timeout(300)
    pg.screenshot(path=out, type='jpeg', quality=90); b.close()
