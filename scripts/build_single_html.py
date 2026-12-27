#!/usr/bin/env python3
"""Assemble l'application web complete (web/) en un seul fichier HTML autonome.

Sortie : dist/DarkSoulsTrilogieGuide.html
- Aucune dependance externe (CSS, JS, donnees DS1/DS2/DS3 et favicon PNG base64 integres).
- Utilisable hors ligne en ouvrant simplement le fichier (file://) sans ZIP ni serveur.
- Ne modifie pas les fichiers sources dans web/.
"""

from __future__ import annotations

import base64
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
WEB_DIR = ROOT / "web"
OUT_DIR = ROOT / "dist"
OUT_FILE = OUT_DIR / "DarkSoulsTrilogieGuide.html"

ICON_TAG = '<link rel="icon" href="./icons/icon-256.png" type="image/png">'
CSS_TAG = '<link rel="stylesheet" href="./styles.css">'
DATA_TAG = '<script src="./data.js"></script>'
APP_TAG = '<script src="./app.js"></script>'

PWA_BLOCK = """  // Manifest PWA & Service Worker uniquement en HTTPS ou localhost (zéro erreur CORS sur file://)
  if (location.protocol === "https:" || location.hostname === "localhost") {
    const ml = document.createElement("link");
    ml.rel = "manifest";
    ml.href = "./manifest.webmanifest";
    document.head.appendChild(ml);
    if ("serviceWorker" in navigator) {
      navigator.serviceWorker.register("./sw.js").catch(() => {});
    }
  }"""


def replace_once(content: str, target: str, replacement: str, label: str) -> str:
    count = content.count(target)
    if count != 1:
        raise RuntimeError(f"Ancrage '{label}' attendu 1 fois, trouve {count} fois.")
    return content.replace(target, replacement, 1)


def escape_inline_script(js: str) -> str:
    return re.sub(r"</script", r"<\\/script", js, flags=re.IGNORECASE)


def escape_inline_style(css: str) -> str:
    return re.sub(r"</style", r"<\\/style", css, flags=re.IGNORECASE)


def main() -> None:
    index_html = (WEB_DIR / "index.html").read_text(encoding="utf-8")
    styles_css = (WEB_DIR / "styles.css").read_text(encoding="utf-8")
    data_js = (WEB_DIR / "data.js").read_text(encoding="utf-8")
    app_js = (WEB_DIR / "app.js").read_text(encoding="utf-8")
    icon_bytes = (WEB_DIR / "icons" / "icon-256.png").read_bytes()
    icon_b64 = base64.b64encode(icon_bytes).decode("ascii")

    # Retire uniquement dans le bundle mono-fichier l'enregistrement manifest/sw.js
    # (inutile dans un fichier HTML autonome et evite tout 404/CORS).
    app_js_patched = replace_once(
        app_js,
        PWA_BLOCK,
        "  // Mode fichier HTML autonome : pas de manifest externe ni de service worker.",
        "bloc PWA",
    )

    # Remplace les 4 ressources externes par leur contenu integre.
    # On utilise des fonctions ou replacements directs sans interpretation regex.
    bundled = replace_once(
        index_html,
        ICON_TAG,
        f'<link rel="icon" href="data:image/png;base64,{icon_b64}" type="image/png">',
        "favicon",
    )
    bundled = replace_once(
        bundled,
        CSS_TAG,
        f"<style>\n{escape_inline_style(styles_css)}\n  </style>",
        "styles.css",
    )
    bundled = replace_once(
        bundled,
        DATA_TAG,
        f"<script>\n{escape_inline_script(data_js)}\n  </script>",
        "data.js",
    )
    bundled = replace_once(
        bundled,
        APP_TAG,
        f"<script>\n{escape_inline_script(app_js_patched)}\n  </script>",
        "app.js",
    )

    # Garde-fou : aucune reference locale relative restante vers ./
    leftover_refs = re.findall(r'(?:src|href)=["\']\./[^"\']+["\']', bundled)
    if leftover_refs:
        raise RuntimeError(f"References locales restantes dans le HTML : {leftover_refs}")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_FILE.write_text(bundled, encoding="utf-8", newline="\n")
    size_bytes = OUT_FILE.stat().st_size
    print(f"Genere : {OUT_FILE} ({size_bytes} octets / {size_bytes / 1024:.1f} Ko)")


if __name__ == "__main__":
    main()
