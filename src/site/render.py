"""Render the landing page (src/site/index.html in the build output) from template.html + strings.py.

One self-contained HTML file: Dutch is rendered into the markup (default language), NL/EN/DE ship
as inline JSON. Imported by build.py, which supplies the release facts (version, checksums, links).
"""
import json, re, sys
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from strings import STRINGS  # noqa: E402

sys.path.insert(0, str(HERE.parents[1] / "scripts"))
import release  # noqa: E402  (shared helper: changelog_html(lang) renders CHANGELOG.md)

_HG_LOGO = (HERE.parent / "hg-logo.svg").read_text(encoding="utf-8").strip()


def hg_logo(cls="hg-logo", size=22):
    """The Homegrown IT Consulting mark, inlined (decorative: the text next to it carries the name)."""
    head = f'<svg xmlns="http://www.w3.org/2000/svg" class="{cls}" viewBox="0 0 100 100" width="{size}" height="{size}" aria-hidden="true" focusable="false">'
    return re.sub(r"^<svg[^>]*>", head, _HG_LOGO, count=1)

LANGS = ("nl", "en", "de")


def svg(d, w=1.8):
    return (f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="{w}" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>')


ICONS = {
    "uc1": svg('<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>'),
    "uc2": svg('<path d="M3 21V10l9-6 9 6v11"/><path d="M9 21v-7h6v7"/><path d="M3 21h18"/>'),
    "uc3": svg('<path d="M12 21s-8-5.2-8-11a4.5 4.5 0 018-2.8A4.5 4.5 0 0120 10c0 5.8-8 11-8 11z"/>'),
    "uc4": svg('<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M8 7V5a2 2 0 012-2h4a2 2 0 012 2v2M3 13h18"/>'),
    "uc5": svg('<path d="M2 9l10-5 10 5-10 5z"/><path d="M6 11v5c0 1.5 3 3 6 3s6-1.5 6-3v-5"/>'),
    "uc6": svg('<path d="M4 3h12l4 4v14H4z"/><path d="M16 3v4h4M8 12h8M8 16h6"/>'),
    "pv1": svg('<rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 018 0v3"/>'),
    "pv2": svg('<path d="M3 3l18 18"/><path d="M10.6 6.2A9.8 9.8 0 0112 6c5 0 8.5 4.2 9.5 6-.4.8-1.3 2.1-2.7 3.3M6.5 7.6C4.5 9 3.2 10.9 2.5 12c1 1.8 4.5 6 9.5 6 1.5 0 2.8-.4 4-1"/><path d="M9.9 9.9a3 3 0 004.2 4.2"/>'),
    "pv3": svg('<path d="M12 3l7 3v5c0 4.5-3 8-7 10-4-2-7-5.5-7-10V6z"/><path d="M9 12l2 2 4-4"/>'),
    "pv4": svg('<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4 3.6-6 8-6s8 2 8 6"/><path d="M3 3l18 18"/>'),
    "sup1": svg('<path d="M2 9l10-5 10 5-10 5z"/><path d="M6 11v5c0 1.5 3 3 6 3s6-1.5 6-3v-5"/>'),
    "sup2": svg('<path d="M14.7 6.3a4 4 0 00-5.4 5.4L3 18l3 3 6.3-6.3a4 4 0 005.4-5.4l-2.6 2.6-2.4-.6-.6-2.4z"/>'),
    "sup3": svg('<path d="M4 13v-2a8 8 0 0116 0v2"/><rect x="3" y="13" width="4" height="6" rx="1.5"/><rect x="17" y="13" width="4" height="6" rx="1.5"/><path d="M19 19c0 1.5-2 2-5 2"/>'),
}
CHECK = svg('<path d="M5 12.5l4.5 4.5L19 7.5"/>', 2.4)


def render(facts, contact=""):
    """facts: VERSION, DATE, YEAR, ZIP_NAME, ZIP_SIZE, ZIP_SHA, HTML_SHA, DOWNLOAD_HREF, changes{nl,en,de},
    license_id (str|None), license_placeholder (bool), source_url, release_url (str|None), attest_cmd (str|None)."""
    keys = set(STRINGS["nl"])
    for lang in ("en", "de"):
        diff = keys ^ set(STRINGS[lang])
        if diff:
            sys.exit(f"landing strings {lang}: key mismatch vs nl: {sorted(diff)}")

    S = {lang: dict(STRINGS[lang]) for lang in LANGS}
    tok = {"VERSION": facts["VERSION"], "DATE": facts["DATE"], "ZIP_SIZE": facts["ZIP_SIZE"], "ZIP_NAME": facts["ZIP_NAME"]}
    for lang in LANGS:
        for k, v in S[lang].items():
            for tk, tv in tok.items():
                v = v.replace(f"[[{tk}]]", tv)
            S[lang][k] = v
        d = S[lang]
        d["cl.list_h"] = release.changelog_html(lang)
        lid = escape(facts.get("license_id") or "EUPL-1.2")
        d["foot.lic_h"] = {
            "nl": f'Licentie: <a href="LICENSE.txt">{lid}</a> (open source): vrij te gebruiken, te bestuderen, aan te passen en te delen onder die voorwaarden. De volledige tekst staat in <a href="LICENSE.txt">LICENSE.txt</a>.',
            "en": f'Licence: <a href="LICENSE.txt">{lid}</a> (open source): free to use, study, modify and share under those terms. The full text is in <a href="LICENSE.txt">LICENSE.txt</a>.',
            "de": f'Lizenz: <a href="LICENSE.txt">{lid}</a> (Open Source): frei nutz-, studier-, änder- und weitergebbar unter diesen Bedingungen. Der vollständige Text steht in <a href="LICENSE.txt">LICENSE.txt</a>.',
        }[lang]
        links = [f'<a href="THIRD-PARTY-NOTICES.txt">{escape(d["foot.third"])}</a> (face-api, MIT · TensorFlow.js, Apache-2.0)',
                 f'<a href="{escape(facts["source_url"])}">{escape(d["foot.src"])}</a>']
        if facts.get("release_url"):
            links.append(f'<a href="{escape(facts["release_url"])}">release v{facts["VERSION"]}</a>')
        d["foot.line_h"] = f'© {facts["YEAR"]} Homegrown IT Consulting · ' + " · ".join(links)
        extra = ""
        if facts.get("release_url"):
            cmd = f'<code>{escape(facts["attest_cmd"])}</code>'
            extra = {
                "nl": f'De ZIP staat op <a href="{escape(facts["release_url"])}">GitHub Releases</a>; GitHub toont daar dezelfde controlesom. IT-beheerders kunnen ook de herkomst controleren: {cmd}',
                "en": f'The ZIP is hosted on <a href="{escape(facts["release_url"])}">GitHub Releases</a>, which shows the same checksum. IT administrators can also verify where it was built: {cmd}',
                "de": f'Die ZIP-Datei liegt auf <a href="{escape(facts["release_url"])}">GitHub Releases</a>; dort steht dieselbe Prüfsumme. IT-Administratoren können auch die Herkunft prüfen: {cmd}',
            }[lang]
        d["ver.extra_h"] = extra
    nl = S["nl"]

    def a(k):
        return f'data-i18n="{k}">{escape(nl[k], quote=False)}'

    def ah(k):
        return f'data-i18n-html="{k}">{nl[k]}'

    uses = "".join(f'<article class="card"><div class="ico">{ICONS[u]}</div><h3 {a(u + ".t")}</h3><p {a(u + ".p")}</p></article>'
                   for u in ("uc1", "uc2", "uc3", "uc4", "uc5", "uc6"))
    ways = (
        f'<article class="way"><span class="n">01</span><h3 {a("w1.t")}</h3><p {ah("w1.p_h")}</p><span class="spacer"></span>'
        f'<a class="btn btn-primary" href="app/" {a("w1.btn")}</a></article>'
        f'<article class="way"><span class="n">02</span><h3 {a("w2.t")}</h3><ul><li {ah("w2.l1_h")}</li><li {ah("w2.l2_h")}</li></ul>'
        f'<p {a("w2.p")}</p><span class="spacer"></span><a class="btn btn-primary" href="app/" {a("w2.btn")}</a></article>'
        f'<article class="way"><span class="n">03</span><h3 {a("w3.t")}</h3><p {ah("w3.p_h")}</p>'
        f'<span class="meta" {ah("w3.meta_h")}</span><span class="spacer"></span>'
        f'<a class="btn btn-primary" href="{escape(facts["DOWNLOAD_HREF"])}" download {a("w3.btn")}</a></article>')
    steps = "".join(f'<article class="step"><h3 {a(s + ".t")}</h3><p {a(s + ".p")}</p><ul><li {a(s + ".l1")}</li><li {a(s + ".l2")}</li></ul></article>'
                    for s in ("s1", "s2", "s3"))
    tips = "".join(f'<article class="card tip"><h3 {a(x + ".t")}</h3><p {a(x + ".p")}</p></article>' for x in ("tip1", "tip2", "tip3", "tip4"))
    priv = "".join(f'<article class="card"><div class="ico">{ICONS[p]}</div><h3 {a(p + ".t")}</h3><p {a(p + ".p")}</p></article>'
                   for p in ("pv1", "pv2", "pv3", "pv4"))
    sup = "".join(f'<article class="card"><div class="ico">{ICONS[p]}</div><h3 {a(p + ".t")}</h3><p {a(p + ".p")}</p></article>'
                  for p in ("sup1", "sup2", "sup3"))
    faq = "".join(f'<details><summary {a(q + ".q")}</summary><p {a(q + ".a")}</p></details>'
                  for q in ("q1", "q2", "q3", "q4", "q5", "q6", "q7"))

    def cell(k, cls=""):
        c = f' class="{cls}"' if cls else ""
        return f'<td{c} data-lbl="__L__" {ah(k)}</td>'

    rows = ""
    for r, (cb, cd) in {"r1": ("y", "y"), "r2": ("y", "p"), "r3": ("y", "")}.items():
        rows += (f'<tr><td {ah("bt." + r)}</td>'
                 + cell("bt." + r + "b", cb).replace("__L__", "bt.h2")
                 + cell("bt." + r + "c", "p" if r != "r1" else "").replace("__L__", "bt.h3")
                 + cell("bt." + r + "d", cd).replace("__L__", "bt.h4") + '</tr>')

    repl = {
        "USES_HTML": uses, "WAYS_HTML": ways, "STEPS_HTML": steps, "TIPS_HTML": tips, "PRIV_HTML": priv,
        "SUP_HTML": sup, "FAQ_HTML": faq, "BT_ROWS": rows, "CHECK": CHECK,
        "DEMO_STAT": nl["demo.stat"].format(b="<b>3</b>"), "DEMO_COUNT": nl["demo.count"].format(n=8, b=3),
        "VERSION": facts["VERSION"], "DATE": facts["DATE"], "HG_LOGO": hg_logo(), "ZIP_NAME": escape(facts["ZIP_NAME"]), "ZIP_SHA": facts["ZIP_SHA"], "HTML_SHA": facts["HTML_SHA"],
        "DOWNLOAD_HREF": escape(facts["DOWNLOAD_HREF"]),
    }
    out = (HERE / "template.html").read_text(encoding="utf-8")
    for k, v in repl.items():
        out = out.replace("{{" + k + "}}", v)

    def sub(m):
        k = m.group(1)
        if k not in nl:
            return m.group(0)
        return escape(nl[k], quote=True) if k.startswith("meta.") else nl[k]

    out = re.sub(r"\{\{([a-z0-9_.]+)\}\}", sub, out)
    if contact and not re.match(r"^(https://|mailto:)[^\s'\"<>]+$", contact):
        sys.exit("CONTACT_URL must start with https:// or mailto: and contain no spaces or quotes")
    out = out.replace("{{CONTACT_URL}}", contact)
    out = out.replace("{{I18N_JSON}}", json.dumps(S, ensure_ascii=False).replace("</", "<\\/"))
    left = re.findall(r"\{\{[^}]+\}\}", out)
    if left:
        sys.exit(f"landing: unresolved placeholders: {sorted(set(left))}")
    return out
