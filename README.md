# Orbis Napoleonicus

Encyclopédie (PWA statique, en anglais) de l'uchronie *Orbis Napoleonicus* : la France l'emporte en 1812, et le récit va jusqu'en 2025.

- `docs/` : le site généré, servi par GitHub Pages (branche `main`, dossier `/docs`).
- `src/` : le générateur. `build.py` lit les documents sources (Timeline.odt, Lore/, Leaders/List of Leaders 2025.docx, map/, logo.png) et écrit le site.
  - `content.py` : textes des époques et des articles, motifs de liens, alias des pays.
  - `parse_tl.py` : lecture de la Timeline.
  - `style.css`, `app.js`, `sw.js` : présentation, recherche, service worker (hors ligne).

## Reconstruire

Dépendances : pandoc, Python 3 avec Pillow et python-docx.

```
python3 -I src/build.py "/chemin/vers/Orbis Napoleonicus" docs
touch docs/.nojekyll
```

La Timeline fait foi en cas de conflit, sauf pour les dirigeants d'un pays, où sa fiche pays l'emporte.
