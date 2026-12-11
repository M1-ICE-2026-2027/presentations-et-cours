# Génère inversion-des-dependances.svg (DIP, DI, IoC et lien avec SOLID).
# Usage : python3 -I outils/gen_dip_ioc.py inversion-des-dependances.svg
import sys

OUT = sys.argv[1]
W, H = 1100, 930
INK, GREY, BLUE, ORANGE, GREEN, RED = "#1e2a4a", "#5b6785", "#3b5bdb", "#e8590c", "#0c8f68", "#c92a2a"
o = []
a = o.append
a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" font-family="\'Helvetica Neue\', Arial, sans-serif" '
  'aria-label="Inversion des dépendances. Avant : le calculateur de prix importe SQLite. Après : le calculateur dépend du port Catalogue, détenu par le domaine, et l\'adaptateur SQLite dépend du port. La racine de composition crée l\'adaptateur et l\'injecte dans le calculateur. Sous le schéma, les cinq principes SOLID, avec le D mis en évidence.">')
a('<title>Inversion des dépendances (DIP), injection (DI) et inversion de contrôle (IoC)</title>')
a('<defs>')
for mid, col in (("dk", INK), ("or", ORANGE), ("gr", GREEN), ("rd", RED)):
    a(f'<marker id="{mid}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0L10 5L0 10z" fill="{col}"/></marker>')
a('</defs>')
a(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')
a(f'<text x="{W/2}" y="40" font-size="26" font-weight="700" fill="{INK}" text-anchor="middle">Inversion des dépendances : DIP, DI et IoC</text>')

def box(x, y, w, h, title, sub=None, fill="#f1f3f5", stroke="#868e96", dash=False, tcol=INK):
    d = ' stroke-dasharray="6 4"' if dash else ""
    a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="2"{d}/>')
    ty = y + h / 2 + (0 if sub else 5)
    a(f'<text x="{x+w/2}" y="{ty-(4 if sub else 0)}" font-size="15" font-weight="700" fill="{tcol}" text-anchor="middle">{title}</text>')
    if sub:
        a(f'<text x="{x+w/2}" y="{ty+14}" font-size="12" fill="{GREY}" text-anchor="middle">{sub}</text>')

def txt(x, y, t, size=12.5, col=GREY, anchor="middle", weight="400"):
    a(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{col}" text-anchor="{anchor}">{t}</text>')

def arrow(x1, y1, x2, y2, col, mid, dash=False, w=3):
    d = ' stroke-dasharray="8 6"' if dash else ""
    a(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}" stroke-width="{w}"{d} marker-end="url(#{mid})"/>')

# ---- Avant
a(f'<rect x="30" y="66" width="1040" height="200" rx="14" fill="#fff5f5" stroke="#ffc9c9"/>')
txt(50, 94, "AVANT : le haut niveau dépend du bas niveau", 16, RED, "start", "700")
box(90, 130, 280, 70, "CalculateurDePrix", "domaine (haut niveau)", "#fff", RED)
box(730, 130, 280, 70, "sqlite3 · _CONNEXION", "infrastructure (bas niveau)", "#fff", RED)
arrow(372, 165, 726, 165, RED, "rd")
txt(549, 154, "importe et crée lui-même", 13, RED, weight="600")
txt(549, 238, "La flèche de code va du domaine vers SQLite : changer de base ou tester sans base oblige à modifier le domaine.", 13, INK)

# ---- Après
a(f'<rect x="30" y="286" width="1040" height="400" rx="14" fill="#f4fbf7" stroke="#b2e5cf"/>')
txt(50, 314, "APRÈS : les deux dépendent d'une abstraction que le domaine possède", 16, GREEN, "start", "700")
# racine de composition
box(380, 340, 340, 52, "Racine de composition", "crée les objets et les assemble (IoC)", "#fff4e6", ORANGE)
# zones
a(f'<rect x="60" y="430" width="590" height="170" rx="12" fill="#e7f5ff" stroke="#74c0fc" stroke-width="1.5"/>')
txt(80, 588, "DOMAINE", 12.5, BLUE, "start", "700")
a(f'<rect x="690" y="430" width="350" height="170" rx="12" fill="#f8f0fc" stroke="#d0bfff" stroke-width="1.5"/>')
txt(710, 588, "INFRASTRUCTURE", 12.5, "#7048e8", "start", "700")
box(90, 490, 230, 70, "CalculateurDePrix", "le client", "#fff", BLUE)
box(390, 490, 230, 70, "Catalogue", "«Protocol» : le port", "#fff", GREEN, dash=True)
box(730, 490, 270, 70, "CatalogueSqlite", "l'adaptateur", "#fff", "#7048e8")
arrow(322, 525, 386, 525, INK, "dk")
txt(354, 480, "dépend de", 12, INK, weight="600")
arrow(726, 525, 624, 525, GREEN, "gr", w=4)
txt(675, 482, "implémente", 12, GREEN, weight="700")
txt(675, 498, "(DIP)", 12, GREEN, weight="700")
# injection / creation
arrow(440, 394, 250, 486, ORANGE, "or", dash=True)
txt(285, 424, "injecte (DI)", 12.5, ORANGE, "end", "700")
arrow(660, 394, 840, 486, ORANGE, "or", dash=True)
txt(790, 424, "crée", 12.5, ORANGE, "start", "700")
txt(550, 634, "La flèche de code de l'adaptateur pointe vers le domaine. À l'exécution, la racine crée l'adaptateur et le donne au calculateur.", 13, INK)
txt(550, 656, "Le calculateur ignore SQLite. Un fake en mémoire (bloc 10) prend la place de l'adaptateur sans toucher au domaine.", 13, INK)

# légende
a(f'<line x1="60" y1="708" x2="110" y2="708" stroke="{INK}" stroke-width="3" marker-end="url(#dk)"/>')
txt(122, 712, "dépendance de code (import)", 12.5, INK, "start")
a(f'<line x1="400" y1="708" x2="450" y2="708" stroke="{ORANGE}" stroke-width="3" stroke-dasharray="8 6" marker-end="url(#or)"/>')
txt(462, 712, "flux à l'exécution : construction et injection", 12.5, INK, "start")

# SOLID
txt(50, 752, "Le lien avec SOLID", 16, INK, "start", "700")
cards = [("S", "Une seule raison|de changer", "CalculateurDePrix ne fait que le prix (bloc 5)"),
         ("O", "Ouvert à|l'extension", "ajouter un adaptateur sans modifier le calculateur"),
         ("L", "Substitution|(Liskov)", "le fake et SQLite respectent le même contrat"),
         ("I", "Interface|étroite", "Catalogue n'a qu'une méthode"),
         ("D", "Inversion des|dépendances", "le port appartient au domaine")]
cw, gap = 196, 15
for i, (l, t, s) in enumerate(cards):
    x = 30 + i * (cw + gap)
    hi = l == "D"
    a(f'<rect x="{x}" y="770" width="{cw}" height="130" rx="12" fill="{"#e6fcf5" if hi else "#f8f9fc"}" stroke="{GREEN if hi else "#c9d0e3"}" stroke-width="{3 if hi else 1.5}"/>')
    a(f'<circle cx="{x+30}" cy="802" r="18" fill="{GREEN if hi else BLUE}"/>')
    txt(x + 30, 808, l, 18, "#fff", weight="700")
    for j, tl in enumerate(t.split("|")):
        txt(x + 56, 800 + j * 16, tl, 13, INK, "start", "700")
    # wrap description
    words, line, y = s.split(), "", 846
    for wd in words:
        if len(line + " " + wd) > 27:
            txt(x + 14, y, line.strip(), 12, GREY, "start"); y += 16; line = wd
        else:
            line += " " + wd
    txt(x + 14, y, line.strip(), 12, GREY, "start")
a('</svg>')
open(OUT, "w", encoding="utf-8").write("\n".join(o) + "\n")
print("ok", OUT)
