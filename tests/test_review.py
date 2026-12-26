#!/usr/bin/env python3
"""Browser test: damaged session files, searching again, undo, removing photos, the WebSocket probe.

    python3 tests/test_review.py                 # Chromium and Firefox (needs Python Playwright and Pillow)
    python3 tests/test_review.py firefox         # one engine
    APP=path/to/index.html python3 tests/test_review.py

The photos are the drawn face of test_browser.py, generated at run time.
"""
import base64, json, os, pathlib, shutil, subprocess, sys, tempfile

from playwright.sync_api import sync_playwright

from test_browser import FIXTURES, ROOT, check, failures, poll
from test_release import WS_PROBE

DONE = "state.photos.length === {n} && state.photos.every(p => p.status === 'done') && !queueRunning"
FACES = "i => state.photos[i].faces.map(f => ({id: f.id, x: f.x, y: f.y, w: f.w, h: f.h, blur: f.blur, source: f.source}))"
# spies: toasts disappear after a few seconds, and Firefox still shows a revoked blob URL from its image cache
SPY = """() => { window.__toasts = []; window.__revoked = new Set();
  const t = toast; toast = (m, ...a) => { window.__toasts.push(m); t(m, ...a); };
  const rv = URL.revokeObjectURL.bind(URL); URL.revokeObjectURL = u => { window.__revoked.add(u); rv(u); }; }"""
ALIVE = "url => !window.__revoked.has(url)"


def face(x, y=0.05, **kw):
    return {"x": x, "y": y, "w": 0.1, "h": 0.15, "score": 0.9, "source": "auto", "blur": False, **kw}


class Run:
    def __init__(self, browser, engine, app):
        self.engine = engine
        self.ctx = browser.new_context(accept_downloads=True, service_workers="block", viewport={"width": 1280, "height": 900})
        self.pg = self.ctx.new_page()
        self.pg.set_default_timeout(120000)
        self.errors, self.dialogs, self.downloads, self.answer = [], [], [], True
        self.pg.on("pageerror", lambda e: self.errors.append(str(e)))
        self.pg.on("download", lambda d: self.downloads.append(d))
        self.pg.on("dialog", self.on_dialog)
        self.pg.goto(app.as_uri())
        poll(self.pg, "typeof modelReady !== 'undefined' && (modelReady || !!modelError)")
        assert self.pg.evaluate("modelReady"), "model did not load"
        self.pg.evaluate(SPY)
        png = base64.b64decode(self.pg.evaluate(FIXTURES)[0].split(",", 1)[1])
        self.files = [{"name": n, "mimeType": "image/png", "buffer": png} for n in ("a.png", "b.png")]

    def on_dialog(self, d):
        if d.type == "confirm":
            self.dialogs.append(d.message)
        d.accept() if self.answer else d.dismiss()

    def check(self, name, ok, detail=""):
        check(self.engine, name, ok, detail)

    def session(self, faces_a, faces_b=None):
        photos = [{"name": f["name"], "size": len(f["buffer"]), "faces": x}
                  for f, x in zip(self.files, [faces_a, faces_b]) if x is not None]
        body = json.dumps({"app": "gezichten-vervagen", "version": 1, "photos": photos}).encode()
        self.pg.set_input_files("#in-session", [{"name": "s.json", "mimeType": "application/json", "buffer": body}])

    def add(self, n=1):
        self.pg.set_input_files("#in-files", self.files[:n])
        poll(self.pg, DONE.format(n=n))

    def faces(self, i=0):
        return self.pg.evaluate(FACES, i)

    def photo_view(self):
        self.pg.click('.step-btn[data-step="review"]')
        self.pg.click('button[data-view="photo"]')
        self.pg.wait_for_selector("#photo-wrap > img")

    def drag(self, x0, y0, x1, y1):
        img = self.pg.locator("#photo-wrap > img")
        img.scroll_into_view_if_needed()
        b = img.bounding_box()
        self.pg.mouse.move(b["x"] + x0 * b["width"], b["y"] + y0 * b["height"])
        self.pg.mouse.down()
        self.pg.mouse.move(b["x"] + x1 * b["width"], b["y"] + y1 * b["height"], steps=4)
        self.pg.mouse.up()
        poll(self.pg, "curPhoto().faces.every(f => !!f.thumbUrl)")


# ---------------------------------------------------------------- #11 damaged session files
def damaged_session(r):
    pg = r.pg
    bad = {"x": "a", "y": None, "w": 9, "h": 9, "blur": True}
    r.session([face(0.1, blur=True), bad], [face(0.1, blur=True)])
    poll(pg, "!!pendingSession")
    r.add(2)
    a = r.faces(0)
    r.check("damaged entry: the photo is searched again", a and all(isinstance(f["x"], (int, float)) and f["w"] <= 1 for f in a), a)
    r.check("damaged entry: a message names the photo", any("a.png" in m for m in pg.evaluate("__toasts")),
            pg.evaluate("__toasts"))
    r.check("damaged entry: the photo is marked for review", pg.evaluate("state.photos.map(p => p.review)") == [True, False])
    r.check("valid entry of the other photo is restored", [f["blur"] for f in r.faces(1)] == [True], r.faces(1))
    pg.click('.step-btn[data-step="export"]')
    r.check("export asks to check the damaged photo", pg.is_visible("#chk-review"), pg.inner_text("#ex-check"))
    r.check("the mark is kept in a saved session", pg.evaluate("JSON.parse(sessionJson()).photos.map(p => !!p.review)") == [True, False])

    for name, entry in [("outside the photo", face(5, blur=True)), ("negative size", face(0.2, w=-0.1)),
                        ("text as blur flag", face(0.2, blur="false")), ("not an object", None), ("faces not a list", "x")]:
        ok = pg.evaluate("""faces => { const p = {name: 'z', size: 1};
            pendingSession = {photos: [{name: 'z', size: 1, faces}], damaged: []};
            const got = takeSavedFaces(p); pendingSession = null; return got === null && p.review === true; }""",
                         entry if isinstance(entry, str) else [entry])
        r.check(f"refused: {name}", ok)
    r.check("a box sticking out over an edge is accepted", pg.evaluate("validFace", face(-0.04, blur=True)))

    # over photos that are already open: current choices and boxes stay
    before = r.faces(1)
    r.session(None, [bad])
    poll(pg, DONE.format(n=2) + " && state.photos[1].review")
    after = r.faces(1)
    r.check("damaged session over an open photo keeps its choices",
            before[0]["id"] in [f["id"] for f in after if f["blur"]], (before, after))

    # a face that cannot be blurred stops the export
    pg.evaluate("state.photos[0].faces.forEach(f => f.blur = true); state.photos[0].faces[0].x = NaN")
    pg.click('.step-btn[data-step="export"]')
    n = len(r.downloads)
    pg.click("#btn-export-zip")
    if pg.is_visible("#ex-confirm"):
        pg.click("#btn-cf-go")
    pg.wait_for_timeout(2000)
    r.check("export stops with an error", "error" in pg.get_attribute("#ex-status", "class") and "a.png" in pg.inner_text("#ex-status")
            and len(r.downloads) == n, pg.inner_text("#ex-status"))
    threw = pg.evaluate("""() => { const c = document.createElement('canvas'); c.width = c.height = 100;
        try { applyEffects(c.getContext('2d'), [{x: NaN, y: 0, w: 1, h: 1}], 100, 100, settings(), 'q'); return false; }
        catch (e) { return true; } }""")
    r.check("applyEffects refuses a face it cannot draw", threw)


# ---------------------------------------------------------------- #13 search again
def search_again(r):
    pg = r.pg
    r.session([])                       # a photo whose face was missed
    poll(pg, "!!pendingSession")
    r.add(1)
    assert r.faces() == []
    pg.evaluate("pendingSession = null")
    pg.click('#view-grid [data-again]')
    poll(pg, DONE.format(n=1))
    found = r.faces()
    r.check("search again finds the missed face", len(found) >= 1, found)

    r.photo_view()
    pg.click(f'#photo-wrap .box[data-f="{found[0]["id"]}"]')            # choice: blur it
    r.drag(0.75, 0.6, 0.92, 0.85)                                       # manual box
    pg.evaluate("""() => { const p = state.photos[0];
        p.faces.push({id: 'gone-blurred', x: .8, y: .05, w: .1, h: .15, score: .9, source: 'auto', blur: true, thumbUrl: ''},
                     {id: 'gone-visible', x: .02, y: .8, w: .1, h: .15, score: .4, source: 'auto', blur: false, thumbUrl: ''}); }""")
    before = {f["id"]: f for f in r.faces()}
    pg.click("#btn-search")
    poll(pg, DONE.format(n=1))
    after = {f["id"]: f for f in r.faces()}
    r.check("matching face keeps its choice", after.get(found[0]["id"], {}).get("blur") is True, after)
    r.check("hand-drawn box is kept", any(f["source"] == "manual" and f["blur"] for f in after.values()), after)
    r.check("blurred face that is not found again stays", "gone-blurred" in after, list(after))
    r.check("visible face that is not found again goes", "gone-visible" not in after and "gone-visible" in before, list(after))
    r.check("no duplicate of the matched face", len(after) == len(before) - 1, (len(before), len(after)))
    r.check("thumbnails exist for all faces", pg.evaluate("state.photos[0].faces.every(f => !!f.thumbUrl)"))
    r.check("undo does not reach back past a new search", pg.is_disabled("#btn-undo"))

    # new settings take effect
    pg.evaluate("() => { window.__min = []; const d = detectFaces; detectFaces = (b, o) => { window.__min.push(o.minScore); return d(b, o); }; }")
    pg.evaluate("() => { const s = document.querySelector('#set-score'); s.value = '0.6'; s.dispatchEvent(new Event('input')); }")
    r.add(2)
    pg.evaluate("window.__min = []")
    pg.click("#btn-search-all")
    poll(pg, DONE.format(n=2) + " && window.__min.length === 2")
    r.check("search all uses the current settings for every photo", pg.evaluate("window.__min") == [0.6, 0.6], pg.evaluate("window.__min"))
    pg.click('.step-btn[data-step="load"]')
    hints = pg.inner_text(".settings-row")
    r.check("the settings say when they take effect", "Opnieuw zoeken" in hints, hints)


# ---------------------------------------------------------------- #14 undo and remove
def undo(r):
    pg = r.pg
    r.session([face(0.1), face(0.4)])
    poll(pg, "!!pendingSession")
    r.add(1)
    r.photo_view()
    state = lambda: [(f["id"], f["blur"]) for f in r.faces()]
    start = state()
    r.check("undo is disabled without changes", pg.is_disabled("#btn-undo"))
    pg.click("#photo-wrap .box >> nth=0")
    pg.keyboard.press("Control+z")
    r.check("undo a toggle (Ctrl+Z)", state() == start, state())
    pg.click("#photo-wrap .box >> nth=1")
    toggled = state()
    pg.keyboard.press("Delete")
    r.check("box deleted", len(state()) == 1, state())
    pg.keyboard.press("Meta+z")
    r.check("undo a deletion (Cmd+Z)", state() == toggled and pg.locator("#photo-wrap .box").count() == 2, state())
    pg.click("#btn-undo")
    r.check("undo button", state() == start, state())
    r.drag(0.7, 0.6, 0.9, 0.85)
    r.check("box drawn", len(state()) == 3, state())
    pg.keyboard.press("Control+z")
    r.check("undo a drawn box", state() == start and pg.locator("#photo-wrap .box").count() == 2, state())
    pg.click("#btn-all-blur")
    pg.click("#btn-none-blur")
    pg.keyboard.press("Control+z")
    r.check("undo 'blur none'", [b for _, b in state()] == [True, True], state())
    pg.keyboard.press("Control+z")
    r.check("undo 'blur all'", state() == start, state())
    pg.click('button[data-view="grid"]')
    pg.click("#view-grid .face >> nth=0")
    pg.keyboard.press("Control+z")
    r.check("undo in the grid", state() == start and not pg.locator("#view-grid .face.is-blur").count(), state())
    for lang in ("nl", "en", "de"):
        pg.click(f'.lang button[data-lang="{lang}"]')
        both = pg.text_content("#hint-grid") + "|" + pg.text_content("#hint-photo")
        r.check(f"{lang}: both help lines list the undo shortcut", all("+Z" in h for h in both.split("|")), both)


def remove(r):
    pg = r.pg
    r.session([face(0.1, blur=True)], [face(0.4)])
    poll(pg, "!!pendingSession")
    r.add(2)
    urls = pg.evaluate("state.photos.map(p => [p.previewUrl, ...p.faces.map(f => f.thumbUrl)])")
    r.answer = False
    pg.click("#view-grid [data-remove] >> nth=0")
    r.check("removing a photo with blurred faces asks first", len(r.dialogs) == 1 and pg.evaluate("state.photos.length") == 2, r.dialogs)
    r.answer = True
    pg.click("#view-grid [data-remove] >> nth=0")
    r.check("photo removed", pg.evaluate("state.photos.map(p => p.name)") == ["b.png"] and pg.evaluate("files.size") == 1)
    r.check("its image data is released", not any(pg.evaluate(ALIVE, u) for u in urls[0]), urls[0])
    r.check("the other photo keeps its image data", all(pg.evaluate(ALIVE, u) for u in urls[1]))
    r.photo_view()
    r.drag(0.7, 0.6, 0.9, 0.85)
    drawn = pg.evaluate("curPhoto().faces[1].thumbUrl")
    pg.click("#btn-undo")                   # the drawn box is gone, its thumbnail still has to be freed
    pg.click("#btn-remove")                 # only visible faces left: no question
    r.check("thumbnail of a box that no longer exists is released too", not pg.evaluate(ALIVE, drawn))
    r.check("removing the last photo returns to loading", pg.is_visible("#screen-load")
            and pg.is_disabled('.step-btn[data-step="export"]') and pg.is_disabled("#btn-undo"))
    pg.evaluate("pendingSession = null")
    r.add(2)
    r.check("removed photos can be added again", pg.evaluate("state.photos.length") == 2)

    # remove while it is being searched
    pg.evaluate("""() => { const d = detectFaces; window.__hold = new Promise(res => window.__go = res);
        detectFaces = async (b, o) => { await window.__hold; return d(b, o); }; }""")
    pg.click("#btn-search-all") if pg.is_visible("#btn-search-all") else (pg.click('.step-btn[data-step="review"]'), pg.click("#btn-search-all"))
    poll(pg, "state.photos[0].status === 'busy'")
    pg.evaluate("window.__busy = state.photos[0]")
    pg.evaluate("removePhoto(window.__busy)")
    pg.evaluate("window.__go()")
    poll(pg, DONE.format(n=1))
    r.check("removing a photo during its search releases it", pg.evaluate("!__busy.previewUrl && !__busy.urls.size && !__busy.faces.length"))


# ---------------------------------------------------------------- #21
def ws_probe(r):
    got = r.pg.evaluate("(" + WS_PROBE + ")('wss://example.com')")
    r.check("WebSocket probe reports a blocked socket as blocked", got.startswith("blocked"), got)


def run(p, engine, app):
    kw = {}
    if engine == "chromium":
        kw["chromium_sandbox"] = True
        if os.environ.get("GV_CHROMIUM"):
            kw["executable_path"] = os.environ["GV_CHROMIUM"]
    browser = getattr(p, engine).launch(**kw)
    try:
        for scenario in (damaged_session, search_again, undo, remove, ws_probe):
            r = None
            try:
                r = Run(browser, engine, app)
                scenario(r)
                r.check(f"{scenario.__name__}: no page errors", not r.errors, r.errors)
            except Exception as e:
                check(engine, f"{scenario.__name__}: completed", False, repr(e)[:400])
            finally:
                if r:
                    r.ctx.close()
    finally:
        browser.close()


def main():
    engines = sys.argv[1:] or ["chromium", "firefox"]
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="gv-review-"))
    try:
        if os.environ.get("APP"):
            app = pathlib.Path(os.environ["APP"]).resolve()
        else:
            subprocess.run([sys.executable, str(ROOT / "build.py"), "--out", str(tmp / "dist")], check=True, stdout=subprocess.DEVNULL)
            app = tmp / "dist/site/app/index.html"
        with sync_playwright() as p:
            for engine in engines:
                print(f"\n{engine}")
                run(p, engine, app)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"\n{'FAILED: ' + str(len(failures)) if failures else 'all checks passed'}")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
