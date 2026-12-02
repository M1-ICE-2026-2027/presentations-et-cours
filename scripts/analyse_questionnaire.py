#!/usr/bin/env python3
"""Récolte les réponses au questionnaire dans les forks du dépôt et produit une analyse anonymisée.

Fonctionnement :
  1. liste les forks du dépôt via `gh api` ;
  2. lit `questionnaire-etudiants.md` sur la branche par défaut de chaque fork ;
  3. ignore la section 1 (identité) ;
  4. écrit les réponses brutes, identifiées par un hash du login, dans --raw-dir (hors dépôt) ;
  5. écrit une analyse agrégée et sans texte libre dans --out.

Le script ne pousse rien. Le commit et le push sont faits à la demande.

Exemple :
  python3 scripts/analyse_questionnaire.py \
      --repo M1-ICE-2026-2027/presentations-et-cours \
      --raw-dir ~/questionnaire-raw \
      --out analyses/questionnaire-analyse.md
"""

from __future__ import annotations

import argparse
import base64
import collections
import hashlib
import json
import re
import statistics
import subprocess
import sys
from pathlib import Path

QUESTIONNAIRE = "questionnaire-etudiants.md"
MIN_GROUP = 3  # en dessous de ce nombre de répondants, on n'affiche pas de détail
SKIP_SECTIONS = {1}  # identité : jamais exploitée
AUTRES = "Autres domaines (ajoutés par les répondants)"
STANDARD_DOMAINS = {  # lignes du modèle ; tout autre libellé est regroupé sous AUTRES
    "Programmation orientée objet", "Java", "C# / .NET", "TypeScript / JavaScript", "Python",
    "Tests unitaires", "TDD (développement piloté par les tests)", "Git et travail en équipe",
    "Docker / conteneurs", "API REST / HTTP", "UML et modélisation",
    "Bases de données relationnelles", "Messagerie (RabbitMQ, Kafka, ou équivalent)",
    "Cloud (AWS, Azure, GCP, ou équivalent)",
}

HEADING_RE = re.compile(r"^## (\d+)\.")
CHECKED_RE = re.compile(r"\[[xX]\]\s*(.*?)\s*(?:&nbsp;|$)")
BOX_RE = re.compile(r"\[[ xX]\]")
ROW_RE = re.compile(r"^\s*\|(.*)\|\s*$")
ANSWER_RE = re.compile(r"Réponse\s*:\s*(.*)$")


def gh_json(args: list[str]):
    out = subprocess.run(["gh", "api", *args], check=True, capture_output=True, text=True).stdout
    return json.loads(out)


def list_forks(repo: str) -> list[str]:
    data = gh_json([f"repos/{repo}/forks", "--paginate"])
    return [f["full_name"] for f in data]


def fetch_questionnaire(full_name: str) -> str | None:
    try:
        data = gh_json([f"repos/{full_name}/contents/{QUESTIONNAIRE}"])
    except subprocess.CalledProcessError:
        return None
    return base64.b64decode(data["content"]).decode("utf-8")


def pseudonym(full_name: str) -> str:
    return hashlib.sha256(full_name.encode("utf-8")).hexdigest()[:12]


def parse(text: str) -> dict:
    """Extrait les réponses par section, sans les sections exclues."""
    section = None
    result = {
        "levels": {},  # domaine -> niveau 0-3
        "known": {},  # notion -> Oui / Un peu / Non
        "checked": collections.defaultdict(list),  # question -> cases cochées
        "free": collections.defaultdict(str),  # question -> texte libre
    }
    question = None
    table_header = None

    for line in text.splitlines():
        heading = HEADING_RE.match(line)
        if heading:
            section = int(heading.group(1))
            question = None
            table_header = None
            continue
        if section is None or section in SKIP_SECTIONS:
            continue

        row = ROW_RE.match(line)
        if row:
            cells = [c.strip() for c in row.group(1).split("|")]
            if table_header is None:
                table_header = cells
                continue
            if all(set(c) <= set("-: ") for c in cells):
                continue
            if section == 3 and len(cells) >= 2 and cells[1].isdigit() and int(cells[1]) in range(4):
                domain = cells[0] if cells[0] in STANDARD_DOMAINS else AUTRES
                result["levels"][domain] = int(cells[1])
            elif section == 4 and len(cells) >= 2 and cells[1] in {"Oui", "Un peu", "Non"}:
                result["known"][cells[0]] = cells[1]
            continue
        table_header = None

        stripped = line.strip()
        if stripped.startswith("- ") and not stripped.startswith("- [") and not stripped.startswith("- Réponse"):
            question = re.sub(r"\s*\[\s*[xX ]?\s*\].*$", "", stripped[2:]).rstrip(" :?")

        if BOX_RE.search(stripped):
            checked = CHECKED_RE.search(stripped)
            if checked and question:
                result["checked"][f"{section}. {question}"].append(checked.group(1).strip())
            continue

        answer = ANSWER_RE.search(stripped)
        if answer and question:
            value = answer.group(1).strip()
            if value:
                result["free"][f"{section}. {question}"] = value
            continue

    return result


def build_report(responses: list[dict]) -> str:
    n = len(responses)
    lines = [
        "# Analyse anonymisée du questionnaire de début de module",
        "",
        f"Répondants : **{n}** (forks dont le questionnaire contient au moins une réponse).",
        "",
        f"Seuil d'affichage : un détail n'est montré qu'à partir de {MIN_GROUP} répondants. "
        "Les réponses libres ne sont jamais reproduites : seul leur nombre compte.",
        "",
    ]

    # Section 3 : niveaux par domaine
    levels: dict[str, list[int]] = collections.defaultdict(list)
    for r in responses:
        for domain, level in r["levels"].items():
            levels[domain].append(level)
    if levels:
        lines += ["## Niveaux déclarés (section 3)", "", "| Domaine | Répondants | Médiane | Distribution (0 / 1 / 2 / 3) |", "| --- | --- | --- | --- |"]
        for domain in sorted(levels):
            vals = levels[domain]
            if len(vals) < MIN_GROUP:
                lines.append(f"| {domain} | {len(vals)} | (non affiché) | (non affiché) |")
                continue
            dist = [vals.count(k) for k in range(4)]
            lines.append(f"| {domain} | {len(vals)} | {statistics.median(vals):g} | {' / '.join(map(str, dist))} |")
        lines.append("")

    # Section 4 : connaissance des notions
    known: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    for r in responses:
        for notion, value in r["known"].items():
            known[notion][value] += 1
    if known:
        lines += ["## Notions connues (section 4)", "", "| Notion | Oui | Un peu | Non |", "| --- | --- | --- | --- |"]
        for notion in sorted(known):
            c = known[notion]
            total = sum(c.values())
            if total < MIN_GROUP:
                lines.append(f"| {notion} | (non affiché) | (non affiché) | (non affiché) |")
            else:
                lines.append(f"| {notion} | {c['Oui']} | {c['Un peu']} | {c['Non']} |")
        lines.append("")

    # Questions à cases
    checked: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    for r in responses:
        for question, options in r["checked"].items():
            for option in options:
                checked[question][option] += 1
    if checked:
        lines += ["## Questions à cases", ""]
        for question in sorted(checked):
            c = checked[question]
            total = sum(c.values())
            lines.append(f"### {question}")
            lines.append("")
            if total < MIN_GROUP:
                lines.append("(non affiché : moins de 3 réponses)")
            else:
                for option, count in c.most_common():
                    lines.append(f"- {option} : {count}")
            lines.append("")

    # Questions ouvertes : seulement le nombre de réponses
    free: collections.Counter = collections.Counter()
    for r in responses:
        for question in r["free"]:
            free[question] += 1
    if free:
        lines += ["## Questions ouvertes", "", "Nombre de répondants ayant écrit une réponse (texte non reproduit) :", ""]
        for question in sorted(free):
            count = free[question]
            shown = str(count) if count >= MIN_GROUP else "moins de 3"
            lines.append(f"- {question} : {shown}")
        lines.append("")

    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--repo", default="M1-ICE-2026-2027/presentations-et-cours")
    parser.add_argument("--raw-dir", required=True, type=Path, help="dossier des données brutes, hors du dépôt")
    parser.add_argument("--out", required=True, type=Path, help="fichier Markdown de sortie")
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent.parent
    raw_dir = args.raw_dir.expanduser().resolve()
    if raw_dir == repo_root or repo_root in raw_dir.parents:
        print("refus : --raw-dir doit être hors du dépôt", file=sys.stderr)
        return 2
    raw_dir.mkdir(parents=True, exist_ok=True)

    responses: list[dict] = []
    for full_name in list_forks(args.repo):
        text = fetch_questionnaire(full_name)
        if text is None:
            continue
        parsed = parse(text)
        has_answer = bool(parsed["levels"] or parsed["known"] or parsed["checked"] or parsed["free"])
        if not has_answer:
            continue
        key = pseudonym(full_name)
        raw = {k: (dict(v) if isinstance(v, collections.defaultdict) else v) for k, v in parsed.items()}
        (raw_dir / f"{key}.json").write_text(json.dumps(raw, ensure_ascii=False, indent=2), encoding="utf-8")
        responses.append(parsed)

    report = build_report(responses)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(report, encoding="utf-8")
    print(f"{len(responses)} réponses lues, analyse écrite dans {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
