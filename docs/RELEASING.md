# Releasing Blur Faces

One standard for all Homegrown IT tools (see the tool standard in the homegrown-ops repo), adapted to this
repository: Blur Faces is free software (EUPL-1.2) and keeps its own `build.py`, which builds the tool, the site and
the release ZIP.

## Files

| File | Purpose |
|---|---|
| `VERSION` | current version `X.Y.Z` (written by the release workflow) |
| `CHANGELOG.md` | `## Unreleased` + `## X.Y.Z — YYYY-MM-DD` blocks, each with `### nl`, `### en`, `### de` bullets |
| `tool.json` | name, slug, tool file, licence, landing URL (read by `scripts/release.py`) |
| `LICENSE` | the EUPL-1.2 text (the build ships it as `LICENSE.txt` with the notices) |
| `scripts/release.py` | `check` / `bump` / `notes` / `info` (shared with the other tools; `package` is not used: `build.py` builds the ZIP) |
| `build.py` | tool + site + release ZIP + checksums + release notes + CSP headers |
| `.github/workflows/release.yml` | create a new version, or redeploy an existing one |
| `.github/workflows/deploy-landing.yml` | PR checks; deploy of the site on push to `main` |
| `tests/test_build.py` | fast tests (stdlib): changelog parsing, `release.py`, full build; run in CI |
| `tests/test_release.py` | browser end-to-end suite (Playwright, Chromium; see `docs/DEPLOY.md`) |

Version and date in the tool: `build.py` fills `__VERSION__` / `__DATE__` into `src/app.html` (footer,
`<meta name="version">`, `<meta name="release-date">`), so `tool.json` lists no `stamp` files. The date is the one of the
newest released changelog block.

## Day to day

1. Change the tool or the site. Add one bullet per user-visible tool change under `## Unreleased` in `CHANGELOG.md`
   (`### nl` and `### en` required, `### de` falls back to en). Create the block if it is not there.
   Landing-only changes need no changelog entry.
2. Open a pull request. CI runs `release.py check`, the unit tests and `build.py` (no deploy).
3. Merge to `main`. The site is deployed to Cloudflare Pages **only if** the GitHub Release for the current `VERSION`
   exists (the download button points at the release asset and must never 404). Otherwise CI prints a notice and
   skips the deploy; the next release deploys the site.

## New version

Actions > **Release** > Run workflow, branch `main`, leave `tag` empty, then choose:

- `bump`: `patch`, `minor`, `major` or `current`, or type an explicit `version` such as `1.0.0` (it wins over `bump`).
- The workflow: checks the deployment settings (nothing is changed when one is missing) → `release.py bump` (rolls
  `## Unreleased` into `## X.Y.Z — <today>`, writes `VERSION`) → `release.py check` → commit "Release vX.Y.Z" and tag →
  one atomic push of `main` + tag → unit tests → `build.py` → build-provenance attestation → GitHub Release (ZIP,
  `SHA256SUMS.txt`, notes from the changelog) → deploy of `dist/site` to Cloudflare Pages → live check.
- `current` releases the `VERSION` already committed (it must be the top released block and not tagged yet). No
  `## Unreleased` block is needed for it; for patch/minor/major it is required (with nl and en bullets).
- The release is published before the site goes live. Releases are immutable: fix mistakes with a new patch version.
- If `main` is protected so that the workflow cannot push, allow GitHub Actions to bypass it, or bump in a PR and
  use `bump: current` after merging (or push the tag yourself).

Pushing a tag `vX.Y.Z` (equal to `VERSION`) runs the same workflow without the bump.

### Redeploy or resume

Run the workflow with `tag` = an existing tag (e.g. `v0.2.0`). It rebuilds that tag and deploys + checks the site only.
If that tag has no GitHub Release yet (an earlier run stopped half-way), the release is published first. Do not use
"Re-run jobs" on a failed bump run; use `tag` instead.

Locally, before opening a PR:

```bash
python3 scripts/release.py check
python3 -m unittest discover -s tests -p "test_build.py" -v
python3 build.py
```

## One-time setup

Repository secrets `CLOUDFLARE_API_TOKEN` (Account · Cloudflare Pages · Edit) and `CLOUDFLARE_ACCOUNT_ID`;
repository variables `CF_PAGES_PROJECT` = `blur-faces` and `GV_BASE_URL` = `https://blur-faces.homegrown-it.cloud/`.
The workflows stop early with a clear message when one is missing. More in `docs/DEPLOY.md` §2a (including the
Cloudflare settings and immutable releases).

Blur Faces is free: nothing is sold through a shop. Training and support are offered separately (contact button on
the site, set with `CONTACT_URL` at build time).
