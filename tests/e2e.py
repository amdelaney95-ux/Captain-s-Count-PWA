"""Browser test for the computer version: serves this folder on a local web server and checks
the manifest and icons, that the game starts, that the service worker takes over, that the
game still opens with the network off, and that progress survives a reload.
Run from anywhere: python3 tests/e2e.py   (needs: pip install playwright && playwright install chromium)
"""
import json, os, struct, sys, threading, functools
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = os.path.join(ROOT, 'tests', 'shots')
os.makedirs(SHOTS, exist_ok=True)
failures = []

def check(ok, what):
    print(('ok   ' if ok else 'FAIL ') + what)
    if not ok:
        failures.append(what)

def png_size(path):
    with open(path, 'rb') as f:
        head = f.read(24)
    assert head[:8] == b'\x89PNG\r\n\x1a\n', path + ' is not a PNG'
    return struct.unpack('>II', head[16:24])

# --- files ---
manifest = json.load(open(os.path.join(ROOT, 'manifest.webmanifest'), encoding='utf-8'))
check(manifest['name'] == "Captain's Count" and manifest['display'] == 'standalone', 'manifest: name and display')
# No "id": then the app's id is its own address. "id": "./" means the root of amdelaney95-ux.github.io,
# which would give every app there the same id, so a device could only install one of them.
check('id' not in manifest or (manifest['id'].startswith('/') and manifest['id'] != '/'), 'manifest: no id shared with the other apps on the site')
for icon in manifest['icons']:
    w, h = png_size(os.path.join(ROOT, icon['src']))
    check(f'{w}x{h}' == icon['sizes'], f"icon {icon['src']} is {icon['sizes']}")
check(png_size(os.path.join(ROOT, 'apple-touch-icon.png')) == (180, 180), 'apple-touch-icon is 180x180')
html = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
for needle in ('rel="manifest"', "register('sw.js')", 'name="captains-count-version"', 'rel="apple-touch-icon"'):
    check(needle in html, f'index.html has {needle}')
check(len(html) > 1_500_000, f'index.html has the whole game inside ({len(html) / 1e6:.1f} MB)')

# --- local web server (GitHub Pages serves the repo under /Captains-Count/, so do the same) ---
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass
    def translate_path(self, path):
        prefix = '/Captains-Count'
        if path.startswith(prefix):
            path = path[len(prefix):] or '/'
        return super().translate_path(path)
server = ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=ROOT))
threading.Thread(target=server.serve_forever, daemon=True).start()
URL = f'http://127.0.0.1:{server.server_address[1]}/Captains-Count/'

def wait_scene(page, key, timeout=60000):
    page.wait_for_function(f"() => window.__game && window.__game.scene.isActive('{key}')", timeout=timeout)

def click_game(page, x, y):
    # game coordinates (1280x800) -> page coordinates
    box = page.eval_on_selector('#game canvas', 'c => { const r = c.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }')
    page.mouse.click(box[0] + x * box[2] / 1280, box[1] + y * box[3] / 800)

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={'width': 1440, 'height': 900})
    page = ctx.new_page()
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))

    page.goto(URL)
    wait_scene(page, 'Title')
    # Chrome's id for the installed app: this game's own address, not the site's root, which every
    # app on amdelaney95-ux.github.io shares (one device could then install only one of them)
    app_id = ctx.new_cdp_session(page).send('Page.getAppId').get('appId') or ''
    check(app_id.startswith(URL), f'Chrome gives it its own app id ({app_id})')
    page.screenshot(path=os.path.join(SHOTS, '1-title.png'))
    check(True, 'game starts at /Captains-Count/ and shows the title screen')
    size = page.eval_on_selector('#game canvas', 'c => { const r = c.getBoundingClientRect(); return [Math.round(r.width), Math.round(r.height)]; }')
    check(size[1] == 900 or size[0] == 1440, f'game fills the window ({size[0]}x{size[1]} in 1440x900)')

    page.wait_for_function("() => navigator.serviceWorker && navigator.serviceWorker.ready.then(() => true)", timeout=30000)
    page.reload()
    wait_scene(page, 'Title')
    controlled = page.evaluate('() => !!navigator.serviceWorker.controller')
    check(controlled, 'service worker controls the page after a reload')
    cached = page.evaluate("async () => (await caches.keys()).length && (await (await caches.open((await caches.keys())[0])).keys()).map(r => new URL(r.url).pathname)")
    check(any(c.endswith('/index.html') for c in cached) and not any(c.endswith('/') for c in cached),
          f'game saved once, as index.html ({len(cached)} files saved)')

    # play: Title -> Profiles, make a player so there's progress to keep
    click_game(page, 470, 420)
    wait_scene(page, 'Profiles')
    check(True, 'PLAY opens the captain screen')
    page.evaluate("() => window.__progress.addProfile('Tester', 0xf28c28)")
    page.wait_for_timeout(500)  # saving is asynchronous
    page.screenshot(path=os.path.join(SHOTS, '2-players.png'))

    # offline
    ctx.set_offline(True)
    page.reload()
    wait_scene(page, 'Title')
    page.screenshot(path=os.path.join(SHOTS, '3-offline.png'))
    check(True, 'game opens with the network off')
    names = page.evaluate("() => window.__progress.profiles.map(p => p.name)")
    check('Tester' in names, 'a captain made before going offline is still there after an offline reload')
    page2 = ctx.new_page()
    page2.goto(URL + 'index.html')
    wait_scene(page2, 'Title')
    check(True, 'index.html address also opens offline')
    ctx.set_offline(False)

    check(not errors, 'no script errors' + (': ' + '; '.join(errors[:3]) if errors else ''))
    browser.close()
server.shutdown()

print()
print('ALL PASSED' if not failures else f'{len(failures)} FAILED')
sys.exit(1 if failures else 0)
