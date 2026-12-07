"""Vérifie la cohérence des données embarquées dans l'app et du site (lancé par la CI avant le build Android).

Usage : python scripts/check_data.py
Sans dépendance externe. Code de sortie 1 en cas d'erreur.
"""
import json
import re
import sys
import unicodedata
from pathlib import Path

import build_site

ROOT = Path(__file__).resolve().parent.parent
MAX_FILE_BYTES = 25 * 1024 * 1024  # limite d'envoi par le site GitHub


def main() -> int:
    errors = []
    index = json.loads((ROOT / "data" / "index.json").read_text(encoding="utf-8"))
    objectifs = json.loads((ROOT / "data" / "objectifs.json").read_text(encoding="utf-8"))

    keys = set()
    for e in index:
        path = ROOT / e["fichier"]
        if not path.is_file():
            errors.append(f"index.json : fichier introuvable {e['fichier']}")
        elif path.stat().st_size > MAX_FILE_BYTES:
            errors.append(f"index.json : {e['fichier']} dépasse 25 Mo")
        k = (e["dossier"], e["version"], e["annee"])
        if k in keys:
            errors.append(f"index.json : entrée en double {k}")
        keys.add(k)

    ids = set()
    for o in objectifs:
        if o["id"] in ids:
            errors.append(f"objectifs.json : id en double {o['id']}")
        ids.add(o["id"])
        if (o["dossier"], o["version"], o["annee"]) not in keys:
            errors.append(f"objectifs.json : {o['id']} ne correspond à aucune entrée de index.json")
        if not o.get("texte", "").strip():
            errors.append(f"objectifs.json : {o['id']} sans texte")

    guides = json.loads((ROOT / "data" / "guides.json").read_text(encoding="utf-8"))
    guide_ids = set()
    for g in guides:
        for field in ("id", "titre", "description", "categorie", "fichier"):
            if not str(g.get(field, "")).strip():
                errors.append(f"guides.json : {g.get('id', '?')} sans « {field} »")
        # L'id devient le nom de l'asset (guides/<id>.pdf) : un slug, donc sans collision possible.
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", g.get("id", "")):
            errors.append(f"guides.json : id « {g.get('id')} » invalide (minuscules, chiffres, tirets)")
        if g.get("id") in guide_ids:
            errors.append(f"guides.json : id en double {g['id']}")
        guide_ids.add(g.get("id"))

    # Chemins comparés octet pour octet (comme un serveur web) : NFC, comme dans le JSON.
    for name, items in (("index.json", index), ("guides.json", guides)):
        for e in items:
            f = e.get("fichier", "")
            if unicodedata.normalize("NFC", f) != f:
                errors.append(f"{name} : chemin non NFC {f!r}")
    for g in guides:
        path = ROOT / g.get("fichier", "")
        if not path.is_file():
            errors.append(f"guides.json : fichier introuvable (nom exact, NFC) {g.get('fichier')}")
        elif path.stat().st_size > MAX_FILE_BYTES:
            errors.append(f"guides.json : {g['fichier']} dépasse 25 Mo")

    if not errors and (ROOT / "index.html").read_text(encoding="utf-8").replace("\r\n", "\n") != build_site.render():
        errors.append("index.html n'est pas à jour : lancer python scripts/build_site.py")

    for e in errors:
        print("ERREUR", e)
    status = "OK" if not errors else f"{len(errors)} erreur(s)"
    print(f"{len(index)} entrées, {len(objectifs)} objectifs, {len(guides)} guides, index.html : {status}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
