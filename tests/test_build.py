#!/usr/bin/env python3
"""Fast, browser-free tests of the release plumbing (stdlib only; run in CI on every pull request).

    python3 -m unittest discover -s tests -p "test_build.py" -v

Covers: CHANGELOG parsing with a leading '## Unreleased' block, scripts/release.py bump/check/notes on a
scratch copy of the repo, and a full build (app footer, landing version/date/changelog in NL/EN/DE, CSP hashes).
The browser end-to-end suite is tests/test_release.py (needs Playwright + Chromium).
"""
import ast, json, pathlib, re, shutil, subprocess, sys, tempfile, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import build  # noqa: E402

CHANGELOG = """# Changelog

## Unreleased

### nl
- Nieuw ding.

### en
- New thing.

## 0.2.0 — 2026-12-01

### nl
- Oud ding `code`.

### en
- Old thing.

### de
- Altes Ding.

## 0.1.0 — 2026-11-01

### nl
- Eerste.

### en
- First.
"""


class ReadChangelog(unittest.TestCase):
    def test_skips_leading_unreleased_block(self):
        date, nl, en, de = build.read_changelog("0.2.0", CHANGELOG)
        self.assertEqual(date, "2026-12-01")
        self.assertEqual(nl, ["Oud ding `code`."])
        self.assertEqual(en, ["Old thing."])
        self.assertEqual(de, ["Altes Ding."])

    def test_without_unreleased_block(self):
        date, nl, _, de = build.read_changelog("0.1.0", CHANGELOG.split("## 0.2.0")[0].replace("## Unreleased", "## 0.1.0 — 2026-11-01"))
        self.assertEqual(date, "2026-11-01")
        self.assertEqual(de, ["New thing."])  # de falls back to en

    def test_version_mismatch_is_an_error(self):
        with self.assertRaises(SystemExit):
            build.read_changelog("0.3.0", CHANGELOG)


class ReleaseScript(unittest.TestCase):
    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp(prefix="gv-rel-"))
        (self.tmp / "scripts").mkdir()
        shutil.copy(ROOT / "scripts/release.py", self.tmp / "scripts/release.py")
        shutil.copy(ROOT / "tool.json", self.tmp / "tool.json")
        (self.tmp / "LICENSE").write_text("EUPL\n")
        (self.tmp / "src").mkdir()
        (self.tmp / "src/app.html").write_text("<html></html>\n")
        (self.tmp / "VERSION").write_text("0.2.0\n")
        (self.tmp / "CHANGELOG.md").write_text(CHANGELOG)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_rel(self, *args, ok=True):
        r = subprocess.run([sys.executable, "-I", str(self.tmp / "scripts/release.py"), *args], capture_output=True, text=True)
        if ok:
            self.assertEqual(r.returncode, 0, r.stderr)
        else:
            self.assertNotEqual(r.returncode, 0)
        return r

    def test_check_passes_with_unreleased_block(self):
        self.assertIn("release check ok", self.run_rel("check").stdout)

    def test_check_detects_version_drift(self):
        (self.tmp / "VERSION").write_text("0.9.9\n")
        self.run_rel("check", ok=False)

    def test_bump_minor_rolls_unreleased(self):
        self.assertEqual(self.run_rel("bump", "minor", "--date", "2026-12-24").stdout.strip(), "0.3.0")
        self.assertEqual((self.tmp / "VERSION").read_text().strip(), "0.3.0")
        text = (self.tmp / "CHANGELOG.md").read_text()
        self.assertIn("## 0.3.0 — 2026-12-24", text)
        self.assertNotIn("## Unreleased", text)
        # build.py reads the rolled block
        self.assertEqual(build.read_changelog("0.3.0", text)[:2], ("2026-12-24", ["Nieuw ding."]))
        self.run_rel("check")
        self.assertIn("Blur Faces 0.3.0", self.run_rel("notes").stdout)

    def test_bump_without_unreleased_fails(self):
        (self.tmp / "CHANGELOG.md").write_text(CHANGELOG.replace("## Unreleased", "## 0.2.1 — 2026-12-02"))
        (self.tmp / "VERSION").write_text("0.2.1\n")
        self.run_rel("bump", "patch", ok=False)
        self.assertEqual(self.run_rel("bump", "current").stdout.strip(), "0.2.1")


class FullBuild(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = pathlib.Path(tempfile.mkdtemp(prefix="gv-build-"))
        r = subprocess.run([sys.executable, str(ROOT / "build.py"), "--out", str(cls.out), "--base-url", "https://example.org/",
                            "--release-repo", "Owner/repo"], capture_output=True, text=True, cwd=ROOT)
        assert r.returncode == 0, r.stdout + r.stderr
        cls.version = (ROOT / "VERSION").read_text().strip()
        cls.date = re.search(rf"^## {re.escape(cls.version)} — (\d{{4}}-\d{{2}}-\d{{2}})", (ROOT / "CHANGELOG.md").read_text(), re.M).group(1)
        cls.index = (cls.out / "site/index.html").read_text(encoding="utf-8")
        cls.app = (cls.out / "site/app/index.html").read_text(encoding="utf-8")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.out, ignore_errors=True)

    def test_app_footer_version_date_branding(self):
        self.assertIn(f"<span data-hg-version>{self.version}</span>", self.app)
        self.assertIn(f"<span data-hg-date>{self.date}</span>", self.app)
        self.assertIn(f'<meta name="version" content="{self.version}">', self.app)
        self.assertIn(f'<meta name="release-date" content="{self.date}">', self.app)
        self.assertIn('<meta name="author" content="Homegrown IT Consulting">', self.app)
        self.assertIn('href="https://homegrown-it.cloud"', self.app)
        for ph in ("__VERSION__", "__DATE__", "__HG_LOGO__", "__CSP__", "__BASE_URL__"):
            self.assertNotIn(ph, self.app)
        self.assertEqual(len(re.findall(r'id="hg-house"', self.app)), 1)   # logo inlined once
        self.assertIn("@media print", self.app)

    def test_app_i18n_has_branding_in_all_languages(self):
        for key in ("hg_by", "hg_lic_line", "hg_lic_btn", "hg_changelog", "hg_lic_title", "hg_lic_p1", "hg_lic_p2", "hg_lic_p3",
                    "hg_lic_full", "hg_lic_third", "hg_close"):
            self.assertEqual(self.app.count(f"{key}:"), 3, key)   # nl, en, de

    def test_csp_hashes_match_inline_scripts(self):
        for page in (self.app, self.index):
            hashes = build.inline_script_hashes(page)
            self.assertEqual(len(hashes), 2)
        headers = (self.out / "site/_headers").read_text()
        for h in build.inline_script_hashes(self.app) + build.inline_script_hashes(self.index):
            self.assertIn(h, headers)

    def test_landing_version_date_licence_branding(self):
        self.assertIn(f"v{self.version}", self.index)
        self.assertIn(self.date, self.index)
        self.assertIn("EUPL-1.2", self.index)
        self.assertIn('href="https://homegrown-it.cloud"', self.index)
        self.assertIn('class="hg-logo"', self.index)
        self.assertIn('href="#changelog"', self.index)

    def test_landing_changelog_in_three_languages(self):
        self.assertEqual(self.index.count('id="changelog"'), 1)
        m = re.search(r"var I18N = (\{.*?\});\n", self.index, re.S)
        i18n = json.loads(m.group(1).replace("<\\/", "</"))
        bodies = {lang: i18n[lang]["cl.list_h"] for lang in ("nl", "en", "de")}
        for lang, body in bodies.items():
            self.assertIn(f"v{self.version}", body, lang)
            self.assertIn("<li>", body, lang)
        self.assertEqual(len(set(bodies.values())), 3)           # really per language
        self.assertIn(bodies["nl"], self.index)                  # NL is rendered into the markup (no-JS default)
        self.assertIn("Lichte weergave", bodies["nl"])
        self.assertIn("Light theme", bodies["en"])
        self.assertIn("Helles Design", bodies["de"])

    def test_landing_has_no_old_release_card(self):
        self.assertNotIn("relList", self.index)


class RepoHygiene(unittest.TestCase):
    def test_release_suite_launches_chromium_with_sandbox(self):
        tree = ast.parse((ROOT / "tests/test_release.py").read_text(encoding="utf-8"))
        launches = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                    and n.func.attr in ("launch", "launch_persistent_context")]
        self.assertTrue(launches)
        for call in launches:
            sandbox = [k.value for k in call.keywords if k.arg == "chromium_sandbox"]
            self.assertTrue(sandbox and ast.literal_eval(sandbox[0]) is True, f"line {call.lineno}: chromium_sandbox=True missing")

    def test_docs_do_not_claim_a_scriptless_download_page(self):
        # the download page has two hash-pinned scripts
        deploy = (ROOT / "docs/DEPLOY.md").read_text(encoding="utf-8")
        self.assertNotIn("no JavaScript", deploy)
        self.assertNotIn("without any script permission", deploy)
        self.assertNotIn("(no scripts)", build.__doc__)

    def test_readme_states_no_version(self):
        # VERSION and CHANGELOG.md are the only places for it: a number in the README goes stale
        self.assertNotRegex((ROOT / "README.md").read_text(encoding="utf-8"), r"\d+\.\d+\.\d+")


if __name__ == "__main__":
    unittest.main()
