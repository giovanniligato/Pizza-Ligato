# CLAUDE.md

Guidance for Claude Code when working in this repository.

## What this is

A static website for **Pizza Ligato**, a non-commercial homemade-pizza hobby project, served by **GitHub Pages** as a *project page* at `https://giovanniligato.github.io/Pizza-Ligato/` (Settings → Pages → Deploy from branch `main`, folder `/ (root)`; `.nojekyll` keeps the build a plain copy).

## Hard rules

- **Never commit `prompt.md`** (git-ignored private notes). Check `git status --short` before every commit.
- **No build step.** Hand-authored HTML/CSS/JS only — no bundlers, no npm, no CDN dependencies (fonts are self-hosted woff2, icons are inline SVG sprites).
- **Relative URLs only.** The site lives under `/Pizza-Ligato/`, so `css/style.css` and `assets/...` — never root-absolute `/css/...`. **One sanctioned exception:** `404.html` carries `<base href="/Pizza-Ligato/">` because GitHub Pages serves it at arbitrary (possibly nested) missing URLs where document-relative paths would break. Never add `<base>` to the other pages, and note the 404 page's assets won't load when opened via a plain local `http.server` (which doesn't serve custom 404s anyway).
- The **inline script in `<head>` must stay first** (right after charset/viewport, before the stylesheet link): it applies theme and language before CSS loads so pages never flash. Every page carries an identical copy.

## Conventions

- **i18n — dual-language DOM.** Every piece of text exists twice, e.g. `<p lang="it">…</p><p lang="en">…</p>`. CSS in `style.css` hides the inactive one via `html[lang="en"] [lang="it"] { display:none }` (and vice versa). Images carry `data-alt-it`/`data-alt-en`; `js/main.js` swaps `alt` on toggle. Default: stored choice → `navigator.language` → Italian markup default.
- **Theming.** CSS custom properties on `:root` (light) overridden by `html[data-theme="dark"]` in `css/style.css`. Persisted in `localStorage["pl-theme"]`; language in `localStorage["pl-lang"]`. `?theme=` / `?lang=` URL params are per-visit overrides (not persisted) — use them for testing and screenshots.
- **Palette** (from the original menu PDF design): charcoal `#1a1a1a`, warm ivory `#faf7f2`, champagne gold `#d4a574` (use `--gold-ink` `#8b6a3f` for small text on light bg — contrast), brown `#8b7355`, ember `#b3542e`.
- **Type**: Cormorant Garamond (display) + Inter (UI/body), latin subsets in `assets/fonts/`.
- **Icons**: 24px stroke inline SVG `<symbol>` sprite at the top of each page's `<body>`, referenced with `<use href="#i-...">`; `currentColor` keeps them theme-aware. Each page carries only the symbols it uses.
- The chef logo is rendered via CSS `mask` (`.logo` class) so it tints with `currentColor` in both themes.

## Asset pipeline (already run; outputs are committed)

Python tooling lives in `scripts/`, run inside the dedicated **conda env `pizza-ligato`** (Python 3.11 — do not install into the base/global env):

```powershell
& "$env:USERPROFILE\miniconda3\Scripts\conda.exe" run -n pizza-ligato python -m pip install -r scripts/requirements.txt
& "$env:USERPROFILE\miniconda3\Scripts\conda.exe" run -n pizza-ligato python scripts/process_images.py       # oven photo sizes, og-image, favicons, logo variants
& "$env:USERPROFILE\miniconda3\Scripts\conda.exe" run -n pizza-ligato python scripts/segment_margherita.py --debug   # rembg cutout (first run downloads ~170 MB model)
& "$env:USERPROFILE\miniconda3\Scripts\conda.exe" run -n pizza-ligato python scripts/generate_qr.py          # print-ready QR into qr/
```

Source images live **outside the repo** and are not committed: the logo at `..\chef.png` (repo parent dir), photos at `~\Downloads\oven.jpeg` and `~\Downloads\margherita.jpeg`. Scripts accept CLI overrides if those move.

## Menu content notes

- Menu content originated from an old `menu.py` reportlab script (repo parent dir) — content reference only.
- Renames/additions the owner requested: "Mar(gheri)ta" → **Marta**; added **Va be'** (pomodoro, mozzarella, salsiccia, olive, peperonata, funghi) and **Corallo** (pesto, mozzarella, salsiccia), both under Speciali.
- The old motto "Sfamato o Rimborsato" was retired; the tagline is **"Dove ogni pizza è un'opera d'arte" / "Where every pizza is a work of art"**.

## Verifying changes

```bash
python -m http.server 8000   # from repo root
```

Check both themes × both languages (`?theme=dark&lang=en` etc.), mobile at ~390px, and that headless screenshots still look right:

```powershell
& "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe" --headless=new --disable-gpu --hide-scrollbars `
  --force-prefers-reduced-motion --window-size=1280,1600 --screenshot="out.png" "http://localhost:8000/?theme=dark&lang=en"
```

(`--force-prefers-reduced-motion` makes `#fragment` URLs jump instantly, so section screenshots work.)
