# Génère architecture-hexagonale.svg (bloc 12 : hexagone, ports, adaptateurs, sens des dépendances).
# Usage : python3 -I outils/gen_hexagone.py architecture-hexagonale.svg
import math
import sys

OUT = sys.argv[1]
W, H = 1100, 790
INK, GREY, PURPLE, ORANGE, GREEN = "#1e2a4a", "#5b6785", "#7048e8", "#e8590c", "#0c8f68"
o = []
a = o.append
a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" font-family="\'Helvetica Neue\', Arial, sans-serif" '
  'aria-label="Architecture hexagonale de bookai. Au centre, l\'hexagone contient le domaine : Book, LibraryMember, CalculateurDePrix. '
  'Sur sa frontière, le cas d\'usage EmprunterUnLivre à gauche, et les ports Catalogue et LivreRepository à droite. '
  'À gauche, l\'adaptateur entrant HTTP ou CLI appelle le cas d\'usage. À droite, les adaptateurs SQLite et en mémoire implémentent les ports. '
  'Toutes les dépendances du code source pointent vers l\'hexagone. En bas, la racine de composition crée les adaptateurs et les injecte.">')
a('<title>Architecture hexagonale de bookai : ports, adaptateurs et sens des dépendances</title>')
a('<defs>')
for mid, col in (("dk", INK), ("or", ORANGE)):
    a(f'<marker id="{mid}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0L10 5L0 10z" fill="{col}"/></marker>')
a('</defs>')
a(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')
a(f'<text x="{W/2}" y="38" font-size="26" font-weight="700" fill="{INK}" text-anchor="middle">Architecture hexagonale : les dépendances pointent vers l\'hexagone</text>')


def txt(x, y, t, size=12.5, col=GREY, anchor="middle", weight="400"):
    a(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{col}" text-anchor="{anchor}">{t}</text>')


def box(x, y, w, h, title, sub=None, fill="#fff", stroke=GREY, tcol=INK, sw=2):
    a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
    if sub:
        txt(x + w / 2, y + h / 2 - 3, title, 14, tcol, "middle", "700")
        txt(x + w / 2, y + h / 2 + 14, sub, 11.5)
    else:
        txt(x + w / 2, y + h / 2 + 5, title, 14, tcol, "middle", "700")


def arrow(x1, y1, x2, y2, col=INK, mid="dk", dash=False, w=3):
    d = ' stroke-dasharray="8 6"' if dash else ""
    a(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}" stroke-width="{w}"{d} marker-end="url(#{mid})"/>')


# Hexagone à côtés verticaux
CX, CY, R = 550, 360, 260
pts = [(CX + R * math.cos(math.radians(90 + 60 * k)) * -1 if False else CX + R * math.sin(math.radians(60 * k)),
        CY - R * math.cos(math.radians(60 * k))) for k in range(6)]
a('<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) + f'" fill="#f3f0ff" stroke="{PURPLE}" stroke-width="4"/>')
txt(CX, 205, "L'HEXAGONE", 13, PURPLE, "middle", "700")
txt(CX, 222, "domaine et ports", 11.5, PURPLE)

# Domaine
box(440, 240, 210, 250, "", None, "#ffffff", PURPLE)
txt(545, 270, "DOMAINE", 14, PURPLE, "middle", "700")
for i, t in enumerate(("Book", "LibraryMember", "CalculateurDePrix")):
    txt(545, 318 + 48 * i, t, 14.5, INK, "middle", "700")
txt(545, 460, "aucun import de sqlite3", 11.5)
txt(545, 475, "ni de framework web", 11.5)

# Ports (sur la frontière droite, x = 775) et cas d'usage (frontière gauche, x = 325)
box(700, 255, 150, 54, "Catalogue", "port (Protocol)", "#fff", PURPLE, PURPLE, 3)
box(700, 411, 150, 54, "LivreRepository", "port (Protocol)", "#fff", PURPLE, PURPLE, 3)
box(250, 333, 150, 54, "EmprunterUnLivre", "cas d'usage", "#fff", PURPLE, PURPLE, 3)

# Le domaine utilise les ports ; le cas d'usage utilise le domaine
arrow(650, 282, 698, 282)
arrow(650, 438, 698, 438)
arrow(402, 360, 438, 360)
txt(674, 272, "utilise", 11)
txt(674, 428, "utilise", 11)

# Adaptateur entrant
txt(110, 262, "ADAPTATEUR ENTRANT", 12, GREY, "middle", "700")
txt(110, 279, "il appelle l'application", 11.5)
box(30, 333, 160, 54, "API HTTP ou CLI", "adaptateur", "#f1f3f5", GREY)
arrow(192, 360, 248, 360)
txt(220, 350, "appelle", 11)

# Adaptateurs sortants
txt(982, 150, "ADAPTATEURS SORTANTS", 12, GREY, "middle", "700")
txt(982, 167, "ils implémentent les ports", 11.5)
box(885, 214, 195, 46, "CatalogueSqlite", None, "#f1f3f5", GREY)
box(885, 274, 195, 46, "CatalogueEnMemoire", None, "#f1f3f5", GREY)
box(885, 380, 195, 46, "LivreRepositorySqlite", None, "#f1f3f5", GREY)
box(885, 440, 195, 46, "LivreRepositoryEnMemoire", None, "#f1f3f5", GREY)
for y in (237, 297):
    arrow(883, y, 852, 282 if y < 280 else 285)
for y in (403, 463):
    arrow(883, y, 852, 435 if y < 420 else 440)

# Racine de composition
box(30, 690, 1045, 54, "Racine de composition : le point d'entrée (main, démarrage du framework)", "supervise le bootup : crée les adaptateurs et les injecte dans l'hexagone", "#fff4e6", ORANGE, "#b34700")
arrow(110, 688, 110, 393, ORANGE, "or", True, 2.5)
arrow(982, 688, 982, 490, ORANGE, "or", True, 2.5)
arrow(550, 688, 550, 640, ORANGE, "or", True, 2.5)
txt(118, 560, "crée", 11.5, "#b34700", "start")
txt(990, 600, "crée", 11.5, "#b34700", "start")
txt(558, 666, "injecte", 11.5, "#b34700", "start")

# Légende
a(f'<line x1="260" y1="768" x2="310" y2="768" stroke="{INK}" stroke-width="3" marker-end="url(#dk)"/>')
txt(320, 772, "dépendance du code source (import) : toujours vers l'intérieur", 12, INK, "start")
a(f'<line x1="700" y1="768" x2="750" y2="768" stroke="{ORANGE}" stroke-width="2.5" stroke-dasharray="8 6" marker-end="url(#or)"/>')
txt(760, 772, "création et injection à l'exécution", 12, "#b34700", "start")

a('</svg>')
open(OUT, "w", encoding="utf-8").write("\n".join(o) + "\n")
