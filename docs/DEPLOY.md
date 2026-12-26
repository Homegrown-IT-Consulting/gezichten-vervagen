# Deploying Blur Faces

## 0. Before the first public release

| # | Open point | Where |
|---|---|---|
| 1 | **Choose the site address**: repository variable `GV_BASE_URL` (see §2a), or `python3 build.py --base-url https://<your-address>/` | README, download page, footer link and Caddyfile all use it |
| 2 | **Make the GitHub repo public** (done: licence EUPL-1.2). The licence notice names the repo as the source location (EUPL Art. 3), so it must be publicly reachable once you distribute the tool | `src/docs/LICENSE.txt`, `src/app.html` |
| 3 | **Check the model licence.** The detector weights were, according to the face-api.js documentation, provided by *yeephycho* and trained on WIDER FACE. The WIDER FACE dataset card lists **CC BY-NC-ND 4.0** (non-commercial). Whether that carries over to a trained model is a legal grey area. Because you distribute as a business, get this checked, or plan the switch to a detector with clear terms | `THIRD-PARTY-NOTICES.txt` item 4 |
| 4 | Run the manual checklist in `docs/TESTPLAN.md` (Firefox, Safari, Windows, macOS, Linux) | |

Every rebuild changes nothing as long as the inputs are the same (reproducible build). Changing the base URL, the licence or the code changes the checksums. That's expected, and the download page always shows the current ones.

## 1. Build

```bash
python3 build.py --base-url https://blur-faces.example.org/
```

You deploy `dist/site/` as-is. `dist/server/Caddyfile` is for Caddy.
**The CSP script hashes in `_headers` and in the Caddyfile belong to this exact build.**
Always deploy the site and the server config of the same build together. A mismatch makes the browser refuse to run the tool (blank page with CSP errors in the console).

## 2a. GitHub Releases + Cloudflare Pages (recommended)

Releases are built **once**, by GitHub Actions (`.github/workflows/release.yml`), started from the Actions tab
(*Run workflow*, which also bumps `VERSION`, rolls the changelog and tags) or by pushing a version tag:

```
Run workflow (bump) ─┐
git tag v0.3.0  ─────┴▶ GitHub Actions: build.py ──┬──▶ GitHub Release   (ZIP + SHA256SUMS.txt, provenance attestation)
                                                     └──▶ Cloudflare Pages (dist/site; download button → release asset)
```

Same bytes in both places, so the checksums on the download page always match the release. A push to `main` runs
`.github/workflows/deploy-landing.yml`: it tests and builds, and deploys the site (e.g. after a text change on the
download page) **only if the GitHub Release for the current `VERSION` exists**; otherwise it skips the deploy with a
notice. Pull requests only test and build. Step by step: `docs/RELEASING.md`.

### One-time setup

1. **Cloudflare: stop the automatic Git builds.** Your Pages project is connected to Git. That can't be switched to
   direct upload, but automatic deployments can be turned off, after which Wrangler can deploy to it:
   Workers & Pages → your project → **Settings → Build → Branch control** → turn off
   *Enable automatic production branch deployments*, and set *Preview branch* to **None**.
   (Environment variables you set in Cloudflare are no longer used; `GV_BASE_URL` moves to GitHub, step 3.)
2. **Cloudflare API token:** My Profile → **API Tokens** → *Create Token* → *Create Custom Token*,
   permission **Account · Cloudflare Pages · Edit**, limited to your account. Copy it.
   Your **Account ID** is on the Workers & Pages overview page.
3. **GitHub:** repository **Settings → Secrets and variables → Actions**:

   | Kind | Name | Value |
   |---|---|---|
   | Secret | `CLOUDFLARE_API_TOKEN` | the token from step 2 |
   | Secret | `CLOUDFLARE_ACCOUNT_ID` | your account ID |
   | Variable | `CF_PAGES_PROJECT` | the Pages project name |
   | Variable | `GV_BASE_URL` | `https://<project>.pages.dev/` (later your own domain) |

4. **GitHub:** **Settings → General → Releases** → enable **immutable releases** (published assets and their tag can
   then never be changed or moved). Do this before the first release.
5. Make the repository **public** before the first release: downloads, attestations and the EUPL source notice all
   point to it. (Build-provenance attestations on a *private* repository need a paid GitHub plan.)

### Releasing

1. Collect the changes under `## Unreleased` in `CHANGELOG.md` (`### nl` / `### en`, optional `### de`) while you work.
2. Optional but recommended: `python3 build.py && python3 -m unittest discover -s tests -p "test_build.py"` and
   `python3 tests/test_release.py --quick`.
3. **Actions → Release → Run workflow** on `main` (leave `tag` empty): `bump` = patch / minor / major (or an explicit
   `version`; `current` releases the `VERSION` already committed). The workflow commits "Release vX.Y.Z", tags it,
   builds, attests, publishes the GitHub Release, deploys the site and compares the live `/app/` with the build.
   Alternative without the bump: bump `VERSION` + changelog yourself, commit, then
   `git tag vX.Y.Z && git push origin main vX.Y.Z`.
4. The workflow stops (changing nothing) if the variables or secrets are missing, and if the tag and `VERSION` differ.
   To redeploy only the site of an existing release, or to finish a release that stopped half-way, run it with
   `tag` = `vX.Y.Z`.

A mistake in a published release can't be fixed in place (immutable): release a new patch version instead.

### Custom domain

Add it in the Pages project (**Custom domains**), change the `GV_BASE_URL` variable, and release a new version
(the address is written into the files at build time).

### Cloudflare features to switch off

Each of these changes the HTML that's served, which conflicts with the strict security policy and/or the published
checksum. Switch them off for this site/zone if they're on:
- Rocket Loader
- Email Address Obfuscation (Scrape Shield)
- Web Analytics *automatic* setup (JS snippet injection) and Zaraz
- Any HTML-rewriting Worker / Snippet on this hostname

### Manual checks after a release

```bash
curl -sI https://<address>/app/ | grep -i -E 'content-security|cache-control'
curl -s https://<address>/app/ | sha256sum          # must equal SHA256SUMS.txt
curl -sI https://<address>/app/manifest.webmanifest | grep -i content-type
gh attestation verify blur-faces-v0.1.0.zip --repo homegrown-it-consulting/gezichten-vervagen
```
If the served `/app/` hash differs from `SHA256SUMS.txt`, something in Cloudflare is rewriting the page (see above).

## 2b. Caddy

1. Copy `dist/site/` to the server, e.g. `/srv/blur-faces/`.
2. Import `dist/server/Caddyfile` in your main Caddyfile (`import /etc/caddy/blur-faces.caddy`), or paste the site block.
   Set the address and root via environment variables or by editing the defaults:
   `GV_SITE_ADDRESS=blur-faces.example.org  GV_SITE_ROOT=/srv/blur-faces`
3. `caddy validate --config /etc/caddy/Caddyfile` then `systemctl reload caddy`.
4. Run the same `curl` checks as above.

Without `--release-repo` / `GV_RELEASE_REPO`, the build hosts the ZIP itself under `/download/` (self-hosted mode).
If Cloudflare proxies a Caddy origin (orange cloud), the features listed in 2a must be off there too.

## 3. Updating to a new version

Cloudflare Pages + GitHub: follow *Releasing* in §2a (or `docs/RELEASING.md`).
Caddy: bump `VERSION` + `CHANGELOG.md` (`python3 scripts/release.py bump patch|minor|major` does both from the `## Unreleased` block), run `python3 build.py --base-url …` and the tests, then deploy `dist/site/`
and `dist/server/Caddyfile` together. Old ZIPs can stay in `download/`.

Installed apps pick up the new version the next time they're opened online. USB copies don't; their users compare
the version in the footer with the download page.

## 4. What the headers do

| Path | Notable headers |
|---|---|
| all | `nosniff`, `Referrer-Policy: no-referrer`, camera/mic/location disabled, no framing, HSTS |
| `/` | CSP that allows only the download page's two inline scripts, pinned by hash (no `unsafe-inline`, no network access) |
| `/app/` | Same CSP as inside the HTML (`connect-src 'none'`), plus `frame-ancestors 'none'`; `no-cache` so updates arrive |
| `/app/sw.js` | Its own CSP (`connect-src 'self'`): the service worker may only fetch the tool's own files |
| `/download/*` | Self-hosted mode only: `Content-Disposition: attachment`, cached as immutable (file names are versioned) |

## 5. Expected console messages

With the developer console open, you'll see **two** messages saying a WebAssembly compile was refused (`wasm-eval`). They come from *long.js*, a small integer-maths helper inside TensorFlow.js. It tries an optional speed-up inside a try/catch; the security policy blocks it and the helper falls back to plain JavaScript. Detection results are unaffected (verified against the validation set). Any **other** CSP message is unexpected and worth reporting.

## Home page (`src/site/`)

`index.html` of the site is generated by `build.py` from `src/site/template.html` + `src/site/strings.py` (NL default, EN, DE; one self-contained file, scripts pinned by hash in `_headers`/Caddyfile). Build-time facts (version, checksums, download link, changelog) are filled in automatically.

- Contact button for training/support: `CONTACT_URL=https://... python3 build.py` (or `mailto:...`). Without it the button stays hidden.
- Keys in `strings.py` must be identical in nl/en/de; the build stops on a mismatch.
- The home page shows the version, release date, licence line, the "A tool by Homegrown IT Consulting" footer (inlined logo from `src/hg-logo.svg`) and a changelog section rendered from `CHANGELOG.md` (all three languages, newest open). The tool shows the same in its footer. Neither adds scripts: the two script hashes per page stay as before.
- Fast tests without a browser: `python3 -m unittest discover -s tests -p "test_build.py" -v` (run in CI on every pull request).
- Tests need Playwright + Chromium. The private photo set is not in the repo: point `GV_TEST_DATA` at a folder with `sample1.jpg` (3 faces) and `sample5.jpg` (5 faces) and run `python3 tests/test_release.py --quick`. Set `CADDY=/path/to/caddy` for the Caddy part and `GV_CHROMIUM=/path/to/chrome` to use a specific Chromium.
