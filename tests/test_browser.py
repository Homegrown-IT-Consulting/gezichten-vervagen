#!/usr/bin/env python3
"""Browser regression test: a transparent image must not show pixels of the image processed before it.

    python3 tests/test_browser.py                 # Chromium and Firefox (needs Python Playwright)
    python3 tests/test_browser.py firefox         # one engine
    APP=path/to/index.html python3 tests/test_browser.py   # an already built app

Builds the app into a temporary directory and opens it from file://. All fixtures are generated at run
time; every http(s)/ws request is blocked and fails the test. Set GV_CHROMIUM to use another Chromium.

Three files of the same size are processed in name order: an opaque red image with a drawn face, then a
PNG and a WebP that are transparent except for a blue corner. Checked for both: preview, effect
preview, detection, face crop, export preview and the exported ZIP.
"""
import base64, io, os, pathlib, shutil, subprocess, sys, tempfile, time, zipfile
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[1]
W, H = 400, 300
NAMES = ["a1_opaque.png", "a2_clear.png", "a3_clear.webp"]
CLEAR = [1, 2]                                    # indexes of the transparent files
# points that are transparent in the fixtures and outside the face and the hand-drawn box
POINTS = [(200, 40), (370, 40), (30, 150), (370, 150), (30, 280), (200, 280), (370, 280)]
BOX = (0.70, 0.55, 0.90, 0.85)                    # manual region, on a transparent area

FIXTURES = """() => {
  const make = (draw, type) => {
    const c = document.createElement('canvas'); c.width = 400; c.height = 300;
    draw(c.getContext('2d'));
    return c.toDataURL(type, 1);
  };
  const oval = (g, x, y, rx, ry, col) => { g.fillStyle = col; g.beginPath(); g.ellipse(x, y, rx, ry, 0, 0, 7); g.fill(); };
  const face = g => {
    g.fillStyle = '#fe0000'; g.fillRect(0, 0, 400, 300);
    g.translate(150, 150); g.filter = 'blur(1.5px)';
    g.fillStyle = '#3b5b92'; g.fillRect(-80, 85, 160, 80);                      // shoulders
    g.fillStyle = '#d9a380'; g.fillRect(-25, 45, 50, 50);                       // neck
    oval(g, 0, -12, 66, 82, '#3a2414'); oval(g, 0, 8, 54, 70, '#e8b896');       // hair, skin
    oval(g, 0, -48, 52, 22, '#3a2414');                                         // fringe
    for (const x of [-22, 22]) {                                                // eyes and brows
      oval(g, x, -9, 15, 9, '#c98f6e'); oval(g, x, -8, 11, 6, '#fff'); oval(g, x, -8, 5, 5.5, '#2b1d12');
      g.strokeStyle = '#3a2414'; g.lineWidth = 5; g.beginPath(); g.moveTo(x - 14, -21); g.quadraticCurveTo(x, -29, x + 14, -21); g.stroke();
    }
    g.strokeStyle = '#b57a5a'; g.lineWidth = 3; g.beginPath(); g.moveTo(-3, -5); g.lineTo(-8, 24); g.lineTo(7, 26); g.stroke();
    oval(g, 0, 44, 22, 8, '#a8423f'); g.fillStyle = '#6d2522'; g.fillRect(-20, 43, 40, 2);   // mouth
  };
  const clear = g => { g.fillStyle = '#0000fe'; g.fillRect(0, 0, 40, 30); };
  return [make(face, 'image/png'), make(clear, 'image/png'), make(clear, 'image/webp')];
}"""

# decode an image (URL or base64 bytes) and return the RGB value at each point, given in 400x300 coordinates
SAMPLE = """async ([src, points]) => {
  let bmp;
  if (src.startsWith('blob:')) { bmp = await loadImg(src); }
  else { bmp = await createImageBitmap(new Blob([Uint8Array.from(atob(src), c => c.charCodeAt(0))])); }
  const c = document.createElement('canvas'); c.width = bmp.width; c.height = bmp.height;
  const g = c.getContext('2d'); g.drawImage(bmp, 0, 0);
  return points.map(([x, y]) => [...g.getImageData(x * bmp.width / 400, y * bmp.height / 300, 1, 1).data].slice(0, 3));
}"""

failures = []


def check(engine, name, ok, detail=""):
    print(f"  {'PASS' if ok else 'FAIL'} [{engine}] {name}" + (f"  {detail}" if detail and not ok else ""), flush=True)
    if not ok:
        failures.append(f"{engine}: {name}")


def poll(pg, expr, timeout=900):   # one detection can take half a minute on a busy machine
    end = time.time() + timeout
    while time.time() < end:
        if pg.evaluate(expr):
            return
        time.sleep(0.3)
    raise TimeoutError(expr)


def white(rgb):
    return all(min(p) >= 250 for p in rgb)


def run(p, engine, app):
    kw = {}
    if engine == "chromium":
        kw["chromium_sandbox"] = True
        if os.environ.get("GV_CHROMIUM"):
            kw["executable_path"] = os.environ["GV_CHROMIUM"]
    browser = getattr(p, engine).launch(**kw)
    external, errors = [], []
    try:
        ctx = browser.new_context(accept_downloads=True, service_workers="block", viewport={"width": 1280, "height": 900})
        ctx.route("**/*", lambda r: (external.append(r.request.url), r.abort())
                  if r.request.url.startswith(("http:", "https:", "ws:", "wss:")) else r.continue_())
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.on("request", lambda r: r.url.startswith(("http:", "https:", "ws:", "wss:")) and external.append(r.url))
        pg.goto(app.as_uri())
        poll(pg, "typeof modelReady !== 'undefined' && (modelReady || !!modelError)")
        assert pg.evaluate("modelReady"), "model did not load"

        urls = pg.evaluate(FIXTURES)
        assert urls[2].startswith("data:image/webp"), "this browser cannot create the WebP fixture"
        files = [{"name": n, "mimeType": "image/webp" if n.endswith("webp") else "image/png",
                  "buffer": base64.b64decode(u.split(",", 1)[1])} for n, u in zip(NAMES, urls)]
        pg.set_input_files("#in-files", files)
        poll(pg, "state.photos.length === 3 && state.photos.every(p => p.status === 'done' || p.status === 'error')")
        assert pg.evaluate("state.photos.map(p => p.status).join()") == "done,done,done"

        def sample(src, points=POINTS):
            return pg.evaluate(SAMPLE, [src, points])

        # detection
        counts = pg.evaluate("state.photos.map(p => p.faces.length)")
        check(engine, "detection: the drawn face is found in the opaque image", counts[0] >= 1, counts)
        for i in CLEAR:
            check(engine, f"detection: no faces in {NAMES[i]}", counts[i] == 0, f"{counts[i]} found")

        # preview
        for i in CLEAR:
            src = pg.evaluate(f"state.photos[{i}].previewUrl")
            got = sample(src)
            check(engine, f"preview: {NAMES[i]} has a white background", white(got), got)
            corner = sample(src, [(10, 10)])[0]
            check(engine, f"preview: {NAMES[i]} keeps its own pixels", corner[2] > 230 and corner[0] < 30, corner)

        # start from a clean set of boxes, so this part does not depend on the detection result
        pg.evaluate("state.photos.forEach((p, i) => { if (i) p.faces = []; else p.faces.forEach(f => f.blur = true); })")
        pg.click('button[data-view="photo"]')

        def stage_src():
            return pg.evaluate("(document.querySelector('#photo-wrap > img') || {}).src || ''")

        def goto_photo(i):
            pg.click(f"#strip .strip-item >> nth={i}")
            poll(pg, f"state.current === {i} && !!document.querySelector('#photo-wrap > img')")

        # hand-drawn box on each transparent image (manual region + face crop)
        for i in CLEAR:
            goto_photo(i)
            poll(pg, f"document.querySelector('#photo-wrap > img').src === state.photos[{i}].previewUrl")
            pg.locator("#photo-wrap > img").scroll_into_view_if_needed()
            b = pg.locator("#photo-wrap > img").bounding_box()
            pg.mouse.move(b["x"] + BOX[0] * b["width"], b["y"] + BOX[1] * b["height"])
            pg.mouse.down()
            pg.mouse.move(b["x"] + BOX[2] * b["width"], b["y"] + BOX[3] * b["height"], steps=4)
            pg.mouse.up()
            poll(pg, f"state.photos[{i}].faces.length === 1 && !!state.photos[{i}].faces[0].thumbUrl")
            got = sample(pg.evaluate(f"state.photos[{i}].faces[0].thumbUrl"), [(200, 150)])
            check(engine, f"face crop: {NAMES[i]} has a white background", white(got), got)

        # effect preview: opaque image first, then the transparent ones
        goto_photo(0)
        pg.click("#btn-preview")
        for i in [0] + CLEAR:
            if i:
                goto_photo(i)
            poll(pg, "(() => { const m = document.querySelector('#photo-wrap > img'); "
                     f"return !!m && state.current === {i} && m.src === previewCache.url && previewCache.key.startsWith(state.photos[{i}].id); }})()")
            if i:
                got = sample(stage_src())
                check(engine, f"effect preview: {NAMES[i]} has a white background", white(got), got)

        # export preview: a zoomed crop around the boxes; the opaque image is shown first
        pg.click('.step-btn[data-step="export"]')
        title = "(document.querySelector('#ex-preview').title)"
        poll(pg, f"{title} === '{NAMES[0]}' && !!document.querySelector('#ex-preview canvas')")
        for i in CLEAR:
            pg.click("#btn-pv-next")
            poll(pg, f"{title} === '{NAMES[i]}'")
            red = pg.evaluate("""() => { const c = document.querySelector('#ex-preview canvas');
              const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let n = 0;
              for (let i = 0; i < d.length; i += 4) if (d[i] > 100 && d[i + 1] < 80 && d[i + 2] < 80) n++;
              return n; }""")
            check(engine, f"export preview: {NAMES[i]} shows nothing of the previous image", red == 0, f"{red} red pixels")

        # export
        pg.check("#ex-all")
        with pg.expect_download(timeout=900000) as dl:
            pg.click("#btn-export-zip")
        with zipfile.ZipFile(io.BytesIO(pathlib.Path(dl.value.path()).read_bytes())) as z:
            out = sorted(z.namelist())
            assert out == ["a1_opaque.jpg", "a2_clear.jpg", "a3_clear.jpg"], out
            jpgs = [base64.b64encode(z.read(n)).decode() for n in out]
        for i in CLEAR:
            got = sample(jpgs[i])
            check(engine, f"export: {NAMES[i]} has a white background", white(got), got)
            corner = sample(jpgs[i], [(10, 10)])[0]
            check(engine, f"export: {NAMES[i]} keeps its own pixels", corner[2] > 230 and corner[0] < 30, corner)

        check(engine, "no external requests", not external, external)
        check(engine, "no page errors", not errors, errors)
    finally:
        browser.close()


def main():
    engines = sys.argv[1:] or ["chromium", "firefox"]
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="gv-browser-"))
    try:
        if os.environ.get("APP"):
            app = pathlib.Path(os.environ["APP"]).resolve()
        else:
            subprocess.run([sys.executable, str(ROOT / "build.py"), "--out", str(tmp / "dist")], check=True, stdout=subprocess.DEVNULL)
            app = tmp / "dist/site/app/index.html"
        with sync_playwright() as p:
            for engine in engines:
                print(f"\n{engine}")
                try:
                    run(p, engine, app)
                except Exception as e:
                    check(engine, "run completed", False, repr(e)[:400])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"\n{'FAILED: ' + str(len(failures)) if failures else 'all checks passed'}")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
