"""Génère index.html : la page de téléchargement de tout le contenu de l'app.

Usage : python scripts/build_site.py          réécrit index.html (racine du dépôt)
        python scripts/build_site.py --check  code 1 si index.html n'est pas à jour

Sources : data/guides.json (guides et documents) et data/index.json (PDF d'objectifs), comme l'app.
Sans dépendance externe ; sortie déterministe (aucune date) : la CI vérifie qu'elle est à jour
via scripts/check_data.py. La page fonctionne sans JavaScript ; le JS ajoute la recherche, le filtre
par année et la version de l'APK (API GitHub). Servie telle quelle par GitHub Pages (.nojekyll).
"""
import html
import json
import re
import sys
import unicodedata
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "index.html"
REPO = "achma-learning/externat-fmpm-docs"
REPO_URL = f"https://github.com/{REPO}"


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def href(repo_path: str) -> str:
    """Chemin relatif encodé octet pour octet (NFC, comme dans git) : un serveur web compare les octets."""
    return quote(unicodedata.normalize("NFC", repo_path), safe="/")


def size_label(n_bytes: int) -> str:
    if n_bytes < 1024 * 1024:
        return f"{max(1, round(n_bytes / 1024))} Ko"
    return f"{n_bytes / (1024 * 1024):.1f} Mo".replace(".", ",")


def norm(s: str) -> str:
    """Même normalisation que la recherche de l'app : sans accents, minuscules."""
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", s.lower()).strip()


def safe_file_name(name: str) -> str:
    """Même règle que safeFileName() de l'app (Labels.kt)."""
    name = re.sub(r'[\\/:*?"<>|]+', "-", name)
    return re.sub(r"\s+", " ", name).strip()[:120]


ICON_DOWNLOAD = ('<svg aria-hidden="true" viewBox="0 0 24 24"><path d="M12 3v12m0 0-5-5m5 5 5-5M5 21h14" '
                 'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>')
ICON_ANDROID = ('<svg aria-hidden="true" viewBox="0 0 24 24"><path fill="currentColor" d="M17.6 9.48l1.84-3.18a.37.37 0 0 0-.64-.37'
                'l-1.87 3.23a11.4 11.4 0 0 0-9.86 0L5.2 5.93a.37.37 0 1 0-.64.37L6.4 9.48A10.8 10.8 0 0 0 1 18h22a10.8 10.8 0 0 0'
                '-5.4-8.52zM7 15.25a1.25 1.25 0 1 1 0-2.5 1.25 1.25 0 0 1 0 2.5zm10 0a1.25 1.25 0 1 1 0-2.5 1.25 1.25 0 0 1 0 2.5z"/></svg>')
ICON_SEARCH = ('<svg aria-hidden="true" viewBox="0 0 24 24"><circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" '
               'stroke-width="2"/><path d="m20 20-4-4" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>')
FAVICON = ("data:image/svg+xml," + quote(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="7" fill="#00695c"/>'
    '<path d="M9 8h10a4 4 0 0 1 4 4v12H13a4 4 0 0 1-4-4z" fill="#9ef2e1"/></svg>', safe=""))

CSS = """
:root{--bg:#f5fbf8;--surface:#fff;--text:#171d1b;--muted:#3f4946;--line:#dae5e1;--primary:#00695c;--on-primary:#fff;
--primary-soft:#cce8e0;--badge:#b8f0b4;--on-badge:#002204;--hero:#00695c;--on-hero:#fff;--focus:#2e7d32}
@media (prefers-color-scheme:dark){:root{--bg:#0e1513;--surface:#161d1b;--text:#dee4e1;--muted:#bec9c5;--line:#3f4946;
--primary:#82d5c5;--on-primary:#00382f;--primary-soft:#334b45;--badge:#155219;--on-badge:#b8f0b4;--hero:#005045;
--on-hero:#dee4e1;--focus:#9cd49a}}
*{box-sizing:border-box}
html{scroll-behavior:smooth;scroll-padding-top:5rem}
body{margin:0;background:var(--bg);color:var(--text);font:16px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
a{color:var(--primary)}
:focus-visible{outline:3px solid var(--focus);outline-offset:2px;border-radius:6px}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.skip{position:absolute;left:-999px;top:0;background:var(--surface);padding:.5rem 1rem;z-index:9}
.skip:focus{left:1rem;top:1rem}
.wrap{max-width:1100px;margin:0 auto;padding:0 1rem}
.hero{background:var(--hero);color:var(--on-hero);padding:2.5rem 0 2rem}
.hero h1{margin:.1rem 0 .4rem;font-size:clamp(1.9rem,5vw,2.6rem);line-height:1.15}
.hero .eyebrow{margin:0;font-size:.85rem;letter-spacing:.08em;text-transform:uppercase;opacity:.85}
.hero .lead{margin:0;max-width:46rem;font-size:1.05rem;opacity:.95}
.jump{display:flex;flex-wrap:wrap;gap:.5rem;margin-top:1.2rem}
.jump a{color:inherit;text-decoration:none;border:1px solid currentColor;border-radius:999px;padding:.3rem .85rem;font-size:.9rem}
.jump a:hover{background:rgba(255,255,255,.12)}
main{padding-bottom:3rem}
h2{font-size:1.45rem;margin:2.4rem 0 .3rem;display:flex;align-items:baseline;gap:.6rem;flex-wrap:wrap}
h2 .count{font-size:.85rem;font-weight:600;color:var(--muted)}
h3{font-size:1rem;color:var(--primary);margin:1.6rem 0 .6rem}
.intro{margin:.2rem 0 0;color:var(--muted);max-width:52rem}
.app{margin-top:-1.2rem;background:var(--surface);border:1px solid var(--line);border-radius:18px;padding:1.2rem 1.3rem;
display:flex;flex-wrap:wrap;gap:1rem 2rem;align-items:center;justify-content:space-between;box-shadow:0 6px 20px rgba(0,0,0,.08)}
.app h2{margin:0 0 .2rem;font-size:1.25rem}
.app p{margin:0;color:var(--muted);max-width:38rem}
.app-actions{display:flex;flex-direction:column;align-items:flex-start;gap:.35rem}
.btn{display:inline-flex;align-items:center;gap:.45rem;border-radius:999px;padding:.5rem 1rem;font-weight:600;
text-decoration:none;border:1px solid var(--primary);color:var(--primary);background:transparent;white-space:nowrap;
font-size:.92rem;min-height:44px}
.btn svg{width:1.15em;height:1.15em;flex:none}
.btn:hover{background:var(--primary-soft)}
.btn.primary{background:var(--primary);color:var(--on-primary);font-size:1rem;padding:.65rem 1.3rem}
.btn.primary:hover{filter:brightness(1.1)}
.meta{font-size:.85rem;color:var(--muted);margin:0}
.tools{position:sticky;top:0;z-index:5;background:var(--bg);padding:.8rem 0;margin-top:1.2rem;display:flex;gap:.6rem;
flex-wrap:wrap;align-items:center;border-bottom:1px solid var(--line)}
.search{flex:1 1 18rem;display:flex;align-items:center;gap:.5rem;background:var(--surface);border:1px solid var(--line);
border-radius:999px;padding:0 1rem;min-height:46px}
.search svg{width:1.2rem;height:1.2rem;color:var(--muted);flex:none}
.search input{flex:1;border:0;background:transparent;color:inherit;font:inherit;min-width:0;padding:.6rem 0}
.search input:focus{outline:none}
.search:focus-within{outline:3px solid var(--focus);outline-offset:1px}
select{font:inherit;color:inherit;background:var(--surface);border:1px solid var(--line);border-radius:999px;
padding:0 .9rem;min-height:46px}
.status{flex-basis:100%;margin:0;font-size:.9rem;color:var(--muted)}
.status:empty{display:none}
ul{list-style:none;margin:0;padding:0}
.docs{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:.8rem}
.doc{background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:1rem 1rem .85rem;display:flex;
flex-direction:column;gap:.6rem}
.doc h4{margin:0;font-size:1.02rem;line-height:1.3}
.doc h4 a{color:inherit;text-decoration:none}
.doc h4 a:hover{text-decoration:underline}
.doc p{margin:0;font-size:.9rem;color:var(--muted)}
.doc .foot{margin-top:auto;display:flex;align-items:center;justify-content:space-between;gap:.5rem;flex-wrap:wrap}
.badge{display:inline-block;background:var(--badge);color:var(--on-badge);border-radius:6px;padding:0 .4rem;
font-size:.78rem;font-weight:600;margin-left:.3rem}
.specs{background:var(--surface);border:1px solid var(--line);border-radius:14px}
.spec{display:flex;gap:.4rem 1rem;align-items:center;flex-wrap:wrap;padding:.65rem 1rem;border-top:1px solid var(--line)}
.spec:first-child{border-top:0}
.spec-name{flex:1 1 14rem;font-weight:600}
.chips{display:flex;flex-wrap:wrap;gap:.4rem}
.chip{display:inline-flex;align-items:center;gap:.35rem;border:1px solid var(--line);border-radius:999px;
padding:.3rem .75rem;font-size:.86rem;text-decoration:none;color:var(--text);background:var(--bg);min-height:36px}
.chip:hover{border-color:var(--primary);color:var(--primary)}
.chip svg{width:1em;height:1em}
.chip small{color:var(--muted)}
[hidden]{display:none!important}
footer{border-top:1px solid var(--line);color:var(--muted);font-size:.88rem;padding:1.5rem 0 2.5rem}
footer p{margin:.3rem 0}
"""

JS = """
(function () {
  var norm = function (s) {
    return s.normalize('NFD').replace(/[\\u0300-\\u036f]/g, '').toLowerCase().replace(/\\s+/g, ' ').trim();
  };
  var q = document.getElementById('q'), year = document.getElementById('year');
  var status = document.getElementById('status');
  document.getElementById('tools').hidden = false;
  var params = new URLSearchParams(location.search);
  q.value = params.get('q') || '';
  year.value = params.get('annee') || '';

  function apply() {
    var words = norm(q.value).split(' ').filter(Boolean), y = year.value, shown = 0;
    var match = function (el) {
      var text = el.getAttribute('data-search');
      return words.every(function (w) { return text.indexOf(w) !== -1; });
    };
    document.querySelectorAll('.doc').forEach(function (el) {
      var ok = match(el);
      el.hidden = !ok; if (ok) shown++;
    });
    document.querySelectorAll('.spec').forEach(function (el) {
      var any = false, nameOk = match(el);
      el.querySelectorAll('.chip').forEach(function (c) {
        var years = c.getAttribute('data-years').split(' ');
        var ok = nameOk && (!y || years.indexOf(y) !== -1);
        c.hidden = !ok; if (ok) { any = true; shown++; }
      });
      el.hidden = !any;
    });
    document.querySelectorAll('[data-group]').forEach(function (g) {
      g.hidden = !g.querySelector('.doc:not([hidden]), .spec:not([hidden])');
    });
    var filtering = words.length || y;
    status.textContent = !filtering ? '' : shown === 0 ? 'Aucun résultat.'
      : shown + (shown > 1 ? ' fichiers trouvés.' : ' fichier trouvé.');
    var p = new URLSearchParams();
    if (q.value.trim()) p.set('q', q.value.trim());
    if (y) p.set('annee', y);
    history.replaceState(null, '', p.toString() ? '?' + p : location.pathname);
  }
  q.addEventListener('input', apply);
  year.addEventListener('change', apply);
  document.addEventListener('keydown', function (e) {
    if (e.key === '/' && document.activeElement !== q) { e.preventDefault(); q.focus(); }
  });
  if (q.value || year.value) apply();

  // Lien direct vers l'APK de la dernière release (sinon : la page Releases, déjà dans le HTML).
  fetch('https://api.github.com/repos/__REPO__/releases/latest')
    .then(function (r) { return r.ok ? r.json() : Promise.reject(r.status); })
    .then(function (rel) {
      var apk = (rel.assets || []).filter(function (a) { return /\\.apk$/i.test(a.name); })[0];
      if (!apk) return;
      document.getElementById('apk-link').href = apk.browser_download_url;
      document.getElementById('apk-label').textContent = 'Télécharger l’APK ' + rel.tag_name;
      var mo = (apk.size / 1048576).toFixed(1).replace('.', ',');
      document.getElementById('apk-meta').textContent =
        mo + ' Mo · ' + new Date(rel.published_at).toLocaleDateString('fr-FR', {day: 'numeric', month: 'long', year: 'numeric'});
    })
    .catch(function () {});
})();
""".replace("__REPO__", REPO)


def doc_item(g: dict) -> str:
    path = ROOT / unicodedata.normalize("NFC", g["fichier"])
    size = size_label(path.stat().st_size)
    etab = g.get("etablissement", "FMPM")
    badge = f'<span class="badge">{esc(etab)}</span>' if etab and etab != "FMPM" else ""
    search = norm(" ".join([g["titre"], g["description"], g.get("categorie", ""), etab]))
    link = href(g["fichier"])
    name = safe_file_name(g["titre"]) + ".pdf"
    return (
        f'<li class="doc" data-search="{esc(search)}">'
        f'<h4><a href="{link}" target="_blank" rel="noopener">{esc(g["titre"])}</a></h4>'
        f'<p>{esc(g["description"])}</p>'
        f'<div class="foot"><span class="meta">PDF · {size}{badge}</span>'
        f'<a class="btn" href="{link}" download="{esc(name)}" '
        f'aria-label="Télécharger {esc(g["titre"])} (PDF, {size})">{ICON_DOWNLOAD}Télécharger</a></div></li>'
    )


def entry_chip(e: dict) -> str:
    is_2022 = e["version"] == "2022"
    year = "Année non précisée" if e["annee"] == "XA" else e["annee"]
    version = "2022" if is_2022 else "ancien"
    pages = e["pages_source"]
    source = f'{"Guide de stage 2022" if is_2022 else "Ancien guide de stage"}, {"pp." if len(pages) > 1 else "p."} ' \
             f'{"-".join(map(str, pages))}'
    size = size_label((ROOT / e["fichier"]).stat().st_size)
    name = safe_file_name(f'{e["nom"]} - {e["annee"]} - objectifs de stage {"2022" if is_2022 else "ancien guide"}') + ".pdf"
    return (
        f'<a class="chip" href="{href(e["fichier"])}" download="{esc(name)}" '
        f'data-years="{" ".join(map(str, e["annees"]))}" title="{esc(source)} · {size}" '
        f'aria-label="{esc(e["nom"])}, {esc(year)}, {"guide 2022" if is_2022 else "ancien guide"} (PDF, {size})">'
        f'{ICON_DOWNLOAD}{esc(year)} · {version} <small>{size}</small></a>'
    )


def render() -> str:
    guides = json.loads((ROOT / "data" / "guides.json").read_text(encoding="utf-8"))
    index = json.loads((ROOT / "data" / "index.json").read_text(encoding="utf-8"))

    doc_groups = {}
    for g in guides:
        doc_groups.setdefault(g.get("categorie") or "Autres documents", []).append(g)
    specs = {}
    for e in index:
        specs.setdefault(e["dossier"], []).append(e)
    spec_groups = {}
    for entries in specs.values():
        spec_groups.setdefault(entries[0]["categorie"], []).append(entries)

    parts = []
    for cat, items in doc_groups.items():
        parts.append(f'<div data-group><h3>{esc(cat)}</h3><ul class="docs">{"".join(map(doc_item, items))}</ul></div>')
    docs_html = "\n".join(parts)

    parts = []
    for cat, groups in spec_groups.items():
        rows = []
        for entries in groups:
            nom = entries[0]["nom"]
            search = norm(f'{nom} {cat} {entries[0]["dossier"].replace("-", " ")}')
            rows.append(f'<li class="spec" data-search="{esc(search)}"><span class="spec-name">{esc(nom)}</span>'
                        f'<span class="chips">{"".join(map(entry_chip, entries))}</span></li>')
        parts.append(f'<div data-group><h3>{esc(cat)}</h3><ul class="specs">{"".join(rows)}</ul></div>')
    specs_html = "\n".join(parts)

    years = "".join(f'<option value="{y}">{y}{"re" if y == 1 else "e"} année</option>' for y in range(1, 7))
    n_docs, n_pdf, n_specs = len(guides), len(index), len(specs)
    has_fmpc = any(g.get("etablissement") == "FMPC (Casablanca)" for g in guides)

    return f"""<!DOCTYPE html>
<!-- Généré par scripts/build_site.py depuis data/guides.json et data/index.json : ne pas modifier à la main. -->
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Externat FMPM — documents à télécharger</title>
<meta name="description" content="Objectifs de stage hospitalier de la FMPM par spécialité, guides, règlements et programmes en PDF, et l'application Android hors ligne.">
<meta name="color-scheme" content="light dark">
<meta name="theme-color" content="#00695c">
<link rel="icon" href="{FAVICON}">
<style>{CSS}</style>
</head>
<body>
<a class="skip" href="#documents">Aller aux documents</a>
<header class="hero">
<div class="wrap">
<p class="eyebrow">Faculté de Médecine et de Pharmacie de Marrakech</p>
<h1>Externat FMPM</h1>
<p class="lead">Guides, règlements, programmes et objectifs de stage par spécialité : tout se télécharge ici en PDF. L'application Android les garde hors ligne, avec une checklist des objectifs.</p>
<nav class="jump" aria-label="Sections de la page">
<a href="#app">Application</a><a href="#documents">Guides et documents ({n_docs})</a><a href="#objectifs">Objectifs de stage ({n_pdf})</a>
</nav>
</div>
</header>
<main class="wrap">
<section id="app" class="app" aria-labelledby="app-title">
<div>
<h2 id="app-title">Application Android</h2>
<p>Checklist des objectifs, recherche plein texte et tous les PDF de cette page. Hors ligne, aucune permission à accorder ; propose elle-même les nouvelles versions. Android 7.0 et plus.</p>
</div>
<div class="app-actions">
<a class="btn primary" id="apk-link" href="{REPO_URL}/releases/latest">{ICON_ANDROID}<span id="apk-label">Télécharger l’APK</span></a>
<p class="meta" id="apk-meta">Dernière version sur GitHub</p>
<a class="meta" href="android/distribution/README-installation.txt">Notice d'installation</a>
</div>
</section>

<div class="tools" id="tools" role="search" hidden>
<label class="search">{ICON_SEARCH}<span class="sr">Rechercher un document ou une spécialité</span>
<input id="q" type="search" placeholder="Rechercher : charte, QCM, cardiologie…" autocomplete="off" spellcheck="false"></label>
<label><span class="sr">Année d'études (filtre les objectifs de stage)</span><select id="year"><option value="">Objectifs : toutes les années</option>{years}</select></label>
<p class="status" id="status" role="status" aria-live="polite"></p>
</div>

<section id="documents" aria-labelledby="documents-title">
<h2 id="documents-title">Guides et documents <span class="count">{n_docs} PDF</span></h2>
<p class="intro">Toucher un titre pour lire le PDF dans le navigateur, « Télécharger » pour l'enregistrer.</p>
{docs_html}
</section>

<section id="objectifs" aria-labelledby="objectifs-title">
<h2 id="objectifs-title">Objectifs de stage <span class="count">{n_pdf} PDF · {n_specs} spécialités</span></h2>
<p class="intro">Un PDF par spécialité, année et version du guide de stage (2022 ou ancienne version). Le choix d'une année ne garde que les stages de cette année.</p>
{specs_html}
</section>
</main>
<footer>
<div class="wrap">
<p>Documents de la Faculté de Médecine et de Pharmacie de Marrakech{", sauf ceux marqués FMPC (Faculté de médecine et de pharmacie de Casablanca)" if has_fmpc else ""}. Site et application personnels, non officiels.</p>
<p>Page générée depuis <a href="{REPO_URL}">le dépôt GitHub</a> (data/guides.json et data/index.json), comme le contenu de l'application.</p>
</div>
</footer>
<script>{JS}</script>
</body>
</html>
"""


def main() -> int:
    page = render()
    if "--check" in sys.argv:
        current = OUTPUT.read_text(encoding="utf-8").replace("\r\n", "\n") if OUTPUT.is_file() else ""
        if current != page:
            print("index.html n'est pas à jour : lancer python scripts/build_site.py")
            return 1
        print("index.html à jour")
        return 0
    OUTPUT.write_text(page, encoding="utf-8", newline="\n")
    print(f"index.html écrit ({len(page.encode('utf-8')) // 1024} Ko)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
