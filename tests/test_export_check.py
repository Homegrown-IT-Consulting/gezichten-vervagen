#!/usr/bin/env python3
"""Browser test: the export screen warns about photos that have not been checked.

    python3 tests/test_export_check.py                 # Chromium and Firefox (needs Python Playwright)
    python3 tests/test_export_check.py firefox         # one engine
    APP=path/to/index.html python3 tests/test_export_check.py

The photos are blank images generated at run time. Their faces come from a session file, so the counts
do not depend on detection: two photos without faces, one with a visible uncertain face (plus a
blurred uncertain one and a certain one), one with a certain face only.
"""
import base64, json, os, pathlib, shutil, subprocess, sys, tempfile, zipfile

from playwright.sync_api import sync_playwright

from test_browser import ROOT, check, failures, poll

NAMES = ["a_empty.png", "b_uncertain.png", "c_certain.png", "d_empty.png"]


def face(x, score, blur=False):
    return {"x": x, "y": 0.3, "w": 0.15, "h": 0.25, "score": score, "source": "auto", "blur": blur}


FACES = [[], [face(0.1, 0.45), face(0.4, 0.5, True), face(0.7, 0.9)], [face(0.4, 0.95)], []]

# wording per language: warning for 2 photos without faces, for 1 uncertain face, the tick box, "export anyway"
TEXTS = {
    "nl": ("2 foto's zonder gevonden gezichten", "1 zichtbaar twijfelgeval in 1 foto", "gecontroleerd", "Toch exporteren"),
    "en": ("2 photos with no faces found", "1 uncertain face still visible in 1 photo", "I have checked", "Export anyway"),
    "de": ("2 Fotos ohne gefundene Gesichter", "1 unsicheres Gesicht noch sichtbar in 1 Foto", "geprüft", "Trotzdem exportieren"),
}


def run(p, engine, app):
    kw = {}
    if engine == "chromium":
        kw["chromium_sandbox"] = True
        if os.environ.get("GV_CHROMIUM"):
            kw["executable_path"] = os.environ["GV_CHROMIUM"]
    browser = getattr(p, engine).launch(**kw)
    try:
        ctx = browser.new_context(accept_downloads=True, service_workers="block", viewport={"width": 1280, "height": 900})
        pg = ctx.new_page()
        pg.set_default_timeout(120000)   # the model blocks the main thread for a while
        errors, downloads = [], []
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.on("download", lambda d: downloads.append(d))
        pg.goto(app.as_uri())
        poll(pg, "typeof modelReady !== 'undefined' && (modelReady || !!modelError)")
        assert pg.evaluate("modelReady"), "model did not load"

        urls = pg.evaluate("""n => Array.from({length: n}, (_, i) => {
          const c = document.createElement('canvas'); c.width = 400 + i; c.height = 300;
          const g = c.getContext('2d'); g.fillStyle = '#888'; g.fillRect(0, 0, c.width, c.height);
          return c.toDataURL('image/png'); })""", len(NAMES))
        files = [{"name": n, "mimeType": "image/png", "buffer": base64.b64decode(u.split(",", 1)[1])} for n, u in zip(NAMES, urls)]
        session = {"app": "gezichten-vervagen", "version": 1,
                   "photos": [{"name": f["name"], "size": len(f["buffer"]), "faces": x} for f, x in zip(files, FACES)]}
        pg.set_input_files("#in-session", [{"name": "s.json", "mimeType": "application/json", "buffer": json.dumps(session).encode()}])
        poll(pg, "!!pendingSession")
        pg.set_input_files("#in-files", files)
        poll(pg, "state.photos.length === 4 && state.photos.every(p => p.status === 'done')")

        def to_export():
            pg.click('.step-btn[data-step="export"]')

        def shown():
            return pg.locator("#strip .strip-item:visible").evaluate_all("els => els.map(e => e.title)")

        def current():
            return pg.inner_text("#ph-title")

        def export_zip(button=None):
            """Click the ZIP button (and then `button` in the dialog) and return the downloaded names."""
            with pg.expect_download() as dl:
                pg.click("#btn-export-zip")
                if button:
                    pg.click(button)
            with zipfile.ZipFile(dl.value.path()) as z:
                return sorted(z.namelist())

        all_jpg = [n.replace(".png", ".jpg") for n in NAMES]
        to_export()
        check(engine, "warning is shown on the export screen", pg.is_visible("#ex-check"))
        for lang, (none, low, ticked, go) in TEXTS.items():
            pg.click(f'.lang button[data-lang="{lang}"]')
            text = pg.inner_text("#ex-check")
            check(engine, f"{lang}: counts photos without faces", none in text, text)
            check(engine, f"{lang}: counts visible uncertain faces", low in text, text)
            check(engine, f"{lang}: asks to confirm the check", ticked in text, text)
            check(engine, f"{lang}: export buttons stay enabled", pg.is_enabled("#btn-export-zip"))
            pg.click("#btn-export-zip")
            dialog = pg.inner_text("#ex-confirm") if pg.is_visible("#ex-confirm") else ""
            check(engine, f"{lang}: asks for confirmation before export", none in dialog and low in dialog and go in dialog, dialog)
            pg.click("#btn-cf-back")
            check(engine, f"{lang}: 'back' closes the dialog", not pg.is_visible("#ex-confirm"))
        pg.click("#btn-export-zip")
        pg.keyboard.press("Escape")
        pg.wait_for_timeout(1500)
        check(engine, "nothing is exported after back or Escape", not downloads and not pg.is_visible("#ex-confirm"), len(downloads))
        pg.click('.lang button[data-lang="en"]')
        got = export_zip("#btn-cf-go")
        check(engine, "'export anyway' exports every photo", got == all_jpg, got)

        # the links open the photos concerned, and only those
        pg.click("#chk-none")
        check(engine, "no-faces link opens the first photo concerned", pg.is_visible("#stage") and current() == NAMES[0], current())
        check(engine, "no-faces link lists only those photos", shown() == [NAMES[0], NAMES[3]], shown())
        pg.keyboard.press("ArrowRight")
        check(engine, "next goes to the next photo concerned", current() == NAMES[3] and pg.is_disabled("#btn-next"), current())
        pg.click("#btn-prev")
        check(engine, "previous goes back", current() == NAMES[0] and pg.is_disabled("#btn-prev"), current())
        pg.click("#btn-check-all")
        check(engine, "'show all photos' lists every photo again", shown() == NAMES and not pg.is_visible("#check-bar"), shown())
        pg.click("#strip .strip-item >> nth=2")
        check(engine, "strip selection works after that", current() == NAMES[2], current())
        to_export()
        pg.click("#chk-low")
        check(engine, "uncertain link opens that photo", current() == NAMES[1] and shown() == [NAMES[1]], (current(), shown()))
        widths = pg.locator("#photo-wrap .box").evaluate_all("els => els.map(e => getComputedStyle(e).borderTopWidth)")
        check(engine, "only the visible uncertain face is outlined", widths == ["4px", "2px", "2px"], widths)
        pg.click('button[data-view="grid"]')
        pg.click('button[data-view="photo"]')
        check(engine, "leaving via the grid ends the check", shown() == NAMES, shown())

        # ticking the box: no more questions, until something new needs a look
        to_export()
        pg.check("#chk-done")
        got = export_zip()
        check(engine, "after ticking, export starts without a dialog", got == all_jpg and not pg.is_visible("#ex-confirm"), got)
        pg.click("#chk-low")
        pg.click("#photo-wrap .box >> nth=0")   # blur the uncertain face
        pg.click("#btn-check-back")
        check(engine, "blurred face leaves the count, tick stays", not pg.is_visible("#chk-low") and pg.is_checked("#chk-done"))
        pg.click('.step-btn[data-step="review"]')
        pg.click("#strip .strip-item >> nth=2")
        pg.click("#photo-wrap .box >> nth=0")
        pg.keyboard.press("Delete")            # removing the only box: a new photo without faces
        to_export()
        check(engine, "a new photo without faces clears the tick", not pg.is_checked("#chk-done") and "3 photos" in pg.inner_text("#chk-none"),
              pg.inner_text("#ex-check"))

        # photos that are not exported are not counted
        pg.uncheck("#ex-all")
        check(engine, "only blurred photos exported: no warning", not pg.is_visible("#ex-check"))
        got = export_zip()
        check(engine, "and no dialog", got == ["b_uncertain.jpg"] and not pg.is_visible("#ex-confirm"), got)

        check(engine, "no page errors", not errors, errors)
    finally:
        browser.close()


def main():
    engines = sys.argv[1:] or ["chromium", "firefox"]
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="gv-check-"))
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
