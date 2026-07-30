<p align="center">
  <img src="assets/img/chef.png" alt="Pizza Ligato logo" width="96">
</p>

<h1 align="center">Pizza Ligato</h1>

<p align="center"><em>Dove ogni pizza è un'opera d'arte · Where every pizza is a work of art</em></p>

<p align="center">
  <a href="https://giovanniligato.github.io/Pizza-Ligato/"><strong>giovanniligato.github.io/Pizza-Ligato</strong></a>
</p>

---

Pizza-Ligato is an open-source hobby project for hosting a personal website used when inviting friends over for homemade pizza. Built by a computer engineer by day and an occasional Pizzaiolo by night, it is a non-commercial project created purely for fun.

## Features

- **Bilingual** — full Italian and English versions with a one-tap language toggle (browser language detected on first visit).
- **Dark & light mode** — follows the OS preference, with a manual toggle persisted across visits.
- **Three pages** — an elegant home page, the complete menu (classics and house signatures), and the slow-fermented dough recipe with no secrets: 20 hours of cold fermentation, wood-fired at 400–450 °C.
- **Fully responsive** — designed mobile-first, from phone to desktop.
- **Printable QR code** — [`qr/pizza-ligato-qr.png`](qr/pizza-ligato-qr.png), a print-ready (~33 cm at 300 dpi) styled QR code with the chef logo, linking to the site.
- **No build step** — hand-authored HTML/CSS/JS, self-hosted fonts, inline SVG icons. What you see in the repo is exactly what GitHub Pages serves.

## Structure

```
index.html            Home
menu.html             Menu — La Nostra Selezione
recipe.html           The slow-fermented dough recipe
404.html              Elegant bilingual 404
css/style.css         Design tokens (light/dark), i18n visibility, all components
js/main.js            Theme + language toggles
assets/               Fonts (woff2), processed images, favicons
qr/                   Print-ready QR code
scripts/              Python tooling that generated the processed assets
```

## Local development

Serve the repo root (any static server works):

```bash
python -m http.server 8000
# → http://localhost:8000/
```

`?theme=dark|light` and `?lang=it|en` URL parameters force a theme/language for a single visit — handy for testing.

## Asset pipeline

Processed images and the QR code are committed; the Python scripts that produced them live in [`scripts/`](scripts/) for reproducibility (source photos stay outside the repo). See [CLAUDE.md](CLAUDE.md) for how to re-run them.

## License

Released under the [MIT License](LICENSE) — a non-commercial hobby project, made with care (and flour). Feel free to reuse anything; the pizzas, however, you'll have to earn an invitation for.
