#!/usr/bin/env python3
"""Build landing/index.html (single self-contained file) from template.html + strings.py.

    python3 landing/src/build.py            # writes landing/index.html

Dutch is rendered into the HTML at build time (default language); EN and DE ship as inline JSON.
Set CONTACT_URL in the environment (https:// or mailto:) to turn the bottom CTA into a contact link.
Left empty, all CTAs scroll to sections of the page. The tool itself is NOT part of this page.
"""
import json, os, re, sys
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from strings import STRINGS  # noqa: E402

keys = set(STRINGS["nl"])
for lang in ("en", "de"):
    diff = keys ^ set(STRINGS[lang])
    if diff:
        sys.exit(f"{lang}: key mismatch vs nl: {sorted(diff)}")

nl = STRINGS["nl"]


def svg(d, w=1.8):
    return (f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="{w}" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>')


ICONS = {
    "uc1": svg('<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>'),    # events (calendar)
    "uc2": svg('<path d="M3 21V10l9-6 9 6v11"/><path d="M9 21v-7h6v7"/><path d="M3 21h18"/>'),            # real estate
    "uc3": svg('<path d="M12 21s-8-5.2-8-11a4.5 4.5 0 018-2.8A4.5 4.5 0 0120 10c0 5.8-8 11-8 11z"/>'),    # care (heart)
    "uc4": svg('<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M8 7V5a2 2 0 012-2h4a2 2 0 012 2v2M3 13h18"/>'),  # business
    "uc5": svg('<path d="M2 9l10-5 10 5-10 5z"/><path d="M6 11v5c0 1.5 3 3 6 3s6-1.5 6-3v-5"/>'),         # education
    "uc6": svg('<path d="M4 3h12l4 4v14H4z"/><path d="M16 3v4h4M8 12h8M8 16h6"/>'),                         # documents
    "pv1": svg('<rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 018 0v3"/>'),
    "pv2": svg('<path d="M3 3l18 18"/><path d="M10.6 6.2A9.8 9.8 0 0112 6c5 0 8.5 4.2 9.5 6-.4.8-1.3 2.1-2.7 3.3M6.5 7.6C4.5 9 3.2 10.9 2.5 12c1 1.8 4.5 6 9.5 6 1.5 0 2.8-.4 4-1"/><path d="M9.9 9.9a3 3 0 004.2 4.2"/>'),
    "pv3": svg('<path d="M12 3l7 3v5c0 4.5-3 8-7 10-4-2-7-5.5-7-10V6z"/><path d="M9 12l2 2 4-4"/>'),
    "pv4": svg('<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4 3.6-6 8-6s8 2 8 6"/><path d="M3 3l18 18"/>'),
    "monitor": svg('<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M12 16v4"/>'),
}
CHECK = svg('<path d="M5 12.5l4.5 4.5L19 7.5"/>', 2.4)


def t(k):
    return nl[k]


def a(k):  # plain-text attribute + NL text
    return f'data-i18n="{k}">{escape(t(k), quote=False)}'


def ah(k):  # html text
    return f'data-i18n-html="{k}">{t(k)}'


uses = "".join(
    f'<article class="card"><div class="ico">{ICONS[u]}</div><h3 {a(u + ".t")}</h3><p {a(u + ".p")}</p></article>'
    for u in ("uc1", "uc2", "uc3", "uc4", "uc5", "uc6"))

steps = "".join(
    f'<article class="step"><h3 {a(s + ".t")}</h3><p {a(s + ".p")}</p>'
    f'<ul><li {a(s + ".l1")}</li><li {a(s + ".l2")}</li></ul></article>'
    for s in ("s1", "s2", "s3"))

tips = "".join(
    f'<article class="card tip"><h3 {a(x + ".t")}</h3><p {a(x + ".p")}</p></article>'
    for x in ("tip1", "tip2", "tip3", "tip4"))

priv = "".join(
    f'<article class="card"><div class="ico">{ICONS[p]}</div><h3 {a(p + ".t")}</h3><p {a(p + ".p")}</p></article>'
    for p in ("pv1", "pv2", "pv3", "pv4"))

faq = "".join(
    f'<details><summary {a(q + ".q")}</summary><p {a(q + ".a")}</p></details>'
    for q in ("q1", "q2", "q3", "q4", "q5", "q6"))

repl = {
    "USES_HTML": uses, "STEPS_HTML": steps, "TIPS_HTML": tips, "PRIV_HTML": priv, "FAQ_HTML": faq,
    "ICON_MONITOR": ICONS["monitor"], "CHECK": CHECK,
    "DEMO_STAT": t("demo.stat").format(b="<b>3</b>"),
    "DEMO_COUNT": t("demo.count").format(n=8, b=3),
}

tpl = (HERE / "template.html").read_text(encoding="utf-8")
out = tpl
for k, v in repl.items():
    out = out.replace("{{" + k + "}}", v)


def sub(m):
    k = m.group(1)
    return escape(nl[k], quote=True) if k in nl and k.startswith("meta.") else (nl[k] if k in nl else m.group(0))


out = re.sub(r"\{\{([a-z0-9_.]+)\}\}", sub, out)

contact = os.environ.get("CONTACT_URL", "").strip()
if contact and not re.match(r"^(https://|mailto:)[^\s'\"<>]+$", contact):
    sys.exit("CONTACT_URL must start with https:// or mailto: and contain no spaces or quotes")
out = out.replace("{{CONTACT_URL}}", contact)
js = json.dumps(STRINGS, ensure_ascii=False).replace("</", "<\\/")
out = out.replace("{{I18N_JSON}}", js)

left = re.findall(r"\{\{[^}]+\}\}", out)
if left:
    sys.exit(f"unresolved placeholders: {sorted(set(left))}")
dest = HERE.parent / "index.html"
dest.write_text(out, encoding="utf-8")
print(f"wrote {dest} ({len(out.encode('utf-8'))} bytes)")
