"""Transcrit en PDF vectoriel les deux tableaux « Architecture modulaire » reçus en image.

Usage : python scripts/build_architecture.py
Écrit others/Architecture modulaire - Docteur en médecine 4+2.pdf et ... pharmacie 5+1.pdf.
Nécessite Chrome ou Chromium (impression HTML -> PDF en mode headless ; variable CHROME pour forcer le binaire)
et, de préférence, la police Carlito (métrique de Calibri, celle du tableau d'origine).

Ce script EST la source du texte : corriger une cellule ici, puis relancer.
Orthographe des images d'origine conservée. {{...}} = texte complété là où l'image était coupée,
rendu en gris italique et signalé en pied de page ; « … » = illisible, jamais inventé.
"""
import html
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

LE = ("Langues étrangères", "lang")
GRAY = ("", "none")

MEDECINE = {
    "fichier": "others/Architecture modulaire - Docteur en médecine 4+2.pdf",
    "titre": "Architecture modulaire du Diplôme de Docteur en médecine : 4 + 2",
    "entetes": ["Modules disciplinaires", "Modules langues", "Modules power skills", "Stages"],
    "stage_cls": "stage-med",
    "lignes": [
        ("S1", ["Anatomie 1", "Chimie biochimie", "Biologie et Génétique fondamentale", "Biostatistique et Santé publique",
                "Biophysique"], LE, ("Méthodologie de travail universitaire et terminologie", "skill"), GRAY),
        ("S2", ["Histologie- Embryologie", "Bactériologie-virologie", "Anatomie 2", "Physiologie 1 (40h)",
                "Hématologie fondamentale Immunologie fondamentale"], LE,
         ("Digital skills et applications en médecine", "skill"), ("Stage d'imme{{rsion}}", "stage-light")),
        ("S3", ["Anatomie 3", "Physiologie 2 (40h)", "Biochimie clinique", "Fonctions vitales et Secourisme (40h)",
                "Séméiologie 1"], LE, ("Art, culture et histoire de la médecine", "skill"), GRAY),
        ("S4", ["Séméiologie 2", "Imagerie médicale", "Maladies Infectieuses/Parasitologie-Mycologie",
                "Anatomie pathologique", "Pharmacologie-Toxicologie"], LE, ("Techniques de communication", "skill"),
         ("Stage de so{{ins}} infirmiers", "stage-light")),
        ("S5", ["Maladies de l'Appareil Digestif", "Maladies de l'Appareil Cardiovasculaire",
                "Maladies de l'Appareil Respiratoire", "Dermatologie (40h)",
                "Endocrinologie, diabétologie et maladies métaboliques (40h)"], LE,
         ("Sciences humaines et sociales (RSE)", "skill"), ("Stages clini{{ques}} -mi-temps (18 semain{{es}})", "stage")),
        ("S6", ["Maladies de l'Appareil Locomoteur", "Pathology du Système nerveux",
                "Cancérologie - Hématologie clinique (40h)", "Immunopathologie clinique - Génétique médicale",
                "Maladies de système - Gériatrie (40h)"], LE, ("Santé numérique IA", "skill"),
         ("Stages clini{{ques}} -mi-temps (18 semain{{es}})", "stage")),
        ("S7", ["Santé de l'enfant 1 (40h)", "Gynécologie Obstétrique", "Médecine préventive et prédictive (40h)",
                "Nephrologie - Urologie", "Médecine sociale, économie de la santé"], LE,
         ("Rédaction médicale et méthodologie de recherche", "skill"),
         ("Stages clini{{ques}} -mi-temps (18 semain{{es}})", "stage")),
        ("S8", ["Urgences réanimation, douleurs soins palliatifs", "Santé mentale", "ORL CMF Ophtalmologie",
                "Santé de l'enfant 2 (40h)", "Médecine légale, Médecine de travail éthique"], LE,
         ("Ethique médicale et Vie professionnelle", "skill"), ("Stages clini{{ques}} -mi-temps (18 semain{{es}})", "stage")),
        ("S9", ["Compétences cliniques médicochirurgicales 1", "Compétences cliniques mère-enfant 1"],
         ("Stages cliniques plein temps (22 semaines)", "span")),
        ("S10", ["Compétences cliniques médicochirurgicales 2", "Compétences cliniques mère-enfant 2"],
         ("Stages cliniques plein temps (22 semaines)", "span")),
        ("S11", ["Médecine de famille"], ("Stages cliniques plein temps (22 semaines)", "span")),
        ("S12", ["Médecine de famille"],
         ("Stages cliniques plein temps (22 semaines) + Soutenance de Thèse de Doctorat en Médecine", "span")),
    ],
    "notes": [],
}

PHARMACIE = {
    "fichier": "others/Architecture modulaire - Docteur en pharmacie 5+1.pdf",
    "titre": "Architecture modulaire du Diplôme de Docteur en pharmacie : 5 + 1",
    "entetes": ["Modules disciplinaires (D)", "Modules langues", "Modules power skills", "Stages"],
    "stage_cls": "stage-pha",
    "lignes": [
        ("S1", ["Biologie Cellulaire", "Physique-Biophysique", "Biologie Végétale", "Chimie Générale/ Chimie Minérale",
                "Mathématiques/ Informatique"], LE, ("Méthodologie de travail universitaire", "skill"), GRAY),
        ("S2", ["Anatomie", "Chimie Analytique I", "Systématique Botanique", "Initiation à la Pharmacie",
                "Histologie/ Embryologie"], LE, ("Digital skills et applications en pharmacie", "skill"), GRAY),
        ("S3", ["Physiologie Végétale", "Physiologie Humaine", "Biochimie Structurale/ Biochimie Métabolique",
                "Chimie Organique I", "Chimie Analytique II"], LE, ("Art, culture et histoire de la pharmacie", "skill"), GRAY),
        ("S4", ["Pharmacologie Générale", "Chimie Organique II", "Bases de la biotechnologie moléculaire",
                "Chimie Analytique Instrumentale", "Immunologie"], LE, ("Techniques de communication", "skill"),
         ("Stage d'initiatio{{n}} (… semaines)", "stage")),
        ("S5", ["Sémiologie pathologique", "Parasitologie / Mycologie", "Bactériologie / Virologie",
                "Essais physicochimiques et nomenclature des médicaments", "Hématologie"], LE,
         ("Sciences humaines et sociales (RSE)", "skill"), GRAY),
        ("S6", ["Chimie thérapeutique I", "Pharmacie Galénique I", "Pharmacologie Spéciale I", "Pharmacognosie I",
                "Toxicologie I"], LE, ("Santé numérique et intelligence artificielle", "skill"),
         ("Stage d'initiati{{on}} (4 semaines)", "stage")),
        ("S7", ["Chimie thérapeutique II", "Pharmacie Galénique II", "Pharmacologie Spéciale II", "Toxicologie II",
                "Pharmacognosie II et Essais des plantes médicinales"], LE,
         ("Rédaction des protocoles pharmaceutiques et méthodologie de recherche", "skill"), GRAY),
        ("S8", ["Médecine sociale , Santé public / Hygiène", "Bromatologie-Hydrologie- Qualité", "Pharmacotechnie",
                "Biochimie Clinique", "Pharmacie Hospitalière"], LE,
         ("Ethique des pratiques pharmaceutiques et vie professionnelle", "skill"),
         ("Stage d'initiati{{on}} (6 semaines)", "stage")),
        ("S9", ["Pharmacie Clinique", "Méthodes d'Analyse Statistiques", "Toxicologie d'urgence – Secourisme",
                "Médicament vétérinaire - Homéopathie – Phytothérapie", "Droit Pharmaceutique"],
         ("2 stages hospitaliers mi-temps (18 semaines)", "span")),
        ("S10", ["Cosmétologie Médicale, Dispositifs Médicaux", "Pharmacie Industrielle", "Biotechnologie Médicale",
                 "Nutrition diététique/ compléments alimentaires", "Gestion pharmaceutique, Economie de la santé"],
         ("2 stages hospitaliers mi-temps (18 semaines)", "span")),
        ("S11", [], ("Stages en milieu professionnel plein-temps (22 semaines)", "span")),
        ("S12", [], ("Stages en milieu professionnel plein-temps (22 semaines) + Soutenance de Thèse de Doctorat en Pharmacie",
                     "span")),
    ],
    "notes": ["« … » : durée du stage d'initiation de S4 illisible sur l'image d'origine (coupée)."],
}

CSS = """
@page { size: A4 landscape; margin: 9mm 9mm 8mm; }
* { box-sizing: border-box; }
body { margin: 0; -webkit-print-color-adjust: exact; print-color-adjust: exact; font-family: Carlito, Calibri, "Liberation Sans", Arial, sans-serif; color: #111; }
h1 { text-align: center; color: #215967; font-size: 19pt; margin: 2mm 0 4mm; }
table { width: 100%; border-collapse: collapse; table-layout: fixed; font-size: 8.6pt; line-height: 1.15; }
th, td { border: 0.6pt solid #222; padding: 1.2mm 1mm; text-align: center; vertical-align: middle;
         overflow-wrap: anywhere; }
th { background: #4472c4; color: #fff; font-weight: bold; font-size: 9pt; }
td.sem { background: #f2f2f2; font-weight: bold; text-align: left; width: 7%; }
td.lang { background: #fff2cc; }
td.skill { background: #e2efda; }
td.none { background: #a5a5a5; }
.stage-med td.stage, .stage-med td.span { background: #5b9bd5; }
.stage-med td.stage-light { background: #ddebf7; }
.stage-pha td.stage, .stage-pha td.span { background: #fce4d6; }
.c { color: #6b6b6b; font-style: italic; }
th .c { color: #c9d6ee; }
.stage-med td.stage .c { color: #e8f0fa; }
footer { margin-top: 3mm; font-size: 7.5pt; color: #444; }
"""


def cell_html(text: str) -> str:
    out = html.escape(text, quote=False)
    return re.sub(r"\{\{(.*?)\}\}", r'<span class="c">\1</span>', out)


def render(doc: dict) -> str:
    h = doc["entetes"]
    rows = [f'<tr><th>{cell_html("{{Se}}mestre")}</th><th colspan="5">{cell_html(h[0])}</th>'
            f'<th>{cell_html(h[1])}</th><th>{cell_html(h[2])}</th><th>{cell_html(h[3])}</th></tr>']
    for ligne in doc["lignes"]:
        sem, disc = ligne[0], ligne[1]
        tds = [f'<td class="sem">{sem}</td>']
        tds += [f"<td>{cell_html(t)}</td>" for t in disc]
        if len(ligne) == 5:  # langues, power skills, stage
            for text, cls in ligne[2:]:
                tds.append(f'<td class="{cls}">{cell_html(text)}</td>')
        else:  # une cellule de stage sur le reste de la ligne
            text, cls = ligne[2]
            tds.append(f'<td class="{cls}" colspan="{8 - len(disc)}">{cell_html(text)}</td>')
        rows.append("<tr>" + "".join(tds) + "</tr>")
    notes = ["Transcription d'un tableau reçu en image (orthographe d'origine conservée). "
             '<span class="c">Gris italique</span> : texte complété là où l\'image d\'origine était coupée.']
    notes += [html.escape(n) for n in doc["notes"]]
    widths = '<colgroup><col style="width:6%">' + '<col style="width:10.6%">' * 5 + \
             '<col style="width:9%"><col style="width:15%"><col style="width:17%"></colgroup>'
    return (f'<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>{html.escape(doc["titre"])}</title>'
            f"<style>{CSS}</style></head><body><h1>{html.escape(doc['titre'])}</h1>"
            f'<table class="{doc["stage_cls"]}">{widths}{"".join(rows)}</table>'
            f'<footer>{"<br>".join(notes)}</footer></body></html>')


def find_chrome() -> str:
    for name in (os.environ.get("CHROME"), "google-chrome", "chromium", "chromium-browser", "chrome"):
        if name and shutil.which(name):
            return shutil.which(name)
    sys.exit("Chrome/Chromium introuvable : définir CHROME=/chemin/vers/chrome")


def main() -> None:
    chrome = find_chrome()
    with tempfile.TemporaryDirectory() as tmp:
        for doc in (MEDECINE, PHARMACIE):
            src = Path(tmp) / "page.html"
            src.write_text(render(doc), encoding="utf-8")
            out = ROOT / unicodedata.normalize("NFC", doc["fichier"])
            subprocess.run([chrome, "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                            f"--print-to-pdf={out}", src.as_uri()], check=True, capture_output=True)
            print(f"{out.relative_to(ROOT)} ({out.stat().st_size // 1024} Ko)")


if __name__ == "__main__":
    main()
