# Génère plan-du-cours.svg (roue du plan du cours).
# Usage : python3 -I outils/gen_plan_roue.py plan-du-cours.svg
import math, sys

OUT = sys.argv[1]
W, H = 1200, 1170
CX, CY, R = 600, 520, 330
STEP = 360 / 14
NODE_R = 24

blocks = [
    (0, ["Ouverture et", "point de départ"], 0),
    (1, ["Test de mutation"], 0),
    (2, ["Refactoring et", "chasse aux smells"], 1),
    (3, ["Typage"], 1),
    (4, ["Typage fort", "et smells"], 1),
    (5, ["Cohésion"], 1),
    (6, ["Dépendances"], 2),
    (7, ["Injection de", "dépendances,", "Factory, Singleton"], 2),
    (8, ["Abstractions et", "Repository"], 2),
    (9, ["Découplage"], 2),
    (10, ["Testabilité :", "bouchons, espions,", "mocks, fakes,", "Testcontainers"], 3),
    (11, ["Tests unitaires,", "sociaux et", "d'intégration"], 3),
    (12, ["Architecture", "hexagonale et VSA"], 4),
    (13, ["Métriques et", "tests d'architecture"], 5),
]
acts = [
    ("Acte 1 · Mesurer", "#3b5bdb"),
    ("Acte 2 · Nettoyer le code", "#0c8f68"),
    ("Acte 3 · Découpler", "#d9480f"),
    ("Acte 4 · Tester", "#c2255c"),
    ("Acte 5 · Architecturer", "#7048e8"),
    ("Acte 6 · Mesurer et boucler", "#e8890c"),
]

def theta(k):
    return -90 + k * STEP

def pt(deg, r):
    a = math.radians(deg)
    return CX + r * math.cos(a), CY + r * math.sin(a)

def f(v):
    return f"{v:.1f}"

o = []
a = o.append
a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" '
  'aria-label="Plan du cours en roue : 14 blocs autour de bookai-python, regroupés en 6 actes (mesurer, nettoyer le code, découpler, tester, architecturer, mesurer et boucler), reliés dans l\'ordre du cours, avec un retour du bloc 13 au bloc 0, et par huit fils thématiques repérés par les lettres A à H." '
  'font-family="\'Helvetica Neue\', Arial, sans-serif">')
a('<title>Plan du cours : du test de mutation à l\'architecture hexagonale</title>')
a('<desc>Les blocs 0 à 13 sont disposés en roue dans le sens horaire. Un fil continu les relie dans l\'ordre du cours et revient du bloc 13 au bloc 0. Des fils en pointillés relient les blocs qui se répondent.</desc>')
a('<defs>')
a('<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f7f9fe"/><stop offset="1" stop-color="#eceff8"/></linearGradient>')
a('<linearGradient id="hub" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#3b5bdb"/><stop offset="1" stop-color="#7048e8"/></linearGradient>')
a('<filter id="shadow" x="-30%" y="-30%" width="160%" height="170%"><feDropShadow dx="0" dy="2" stdDeviation="3" flood-color="#1e2a4a" flood-opacity="0.18"/></filter>')
a('</defs>')
a(f'<rect x="0" y="0" width="{W}" height="{H}" fill="url(#bg)"/>')
a('<text x="40" y="50" font-size="26" font-weight="700" fill="#1e2a4a">Du test de mutation à l\'architecture hexagonale</text>')
a('<text x="40" y="76" font-size="14" fill="#5b6785">Plan du cours · bookai-python · 14 blocs en 6 actes, lus dans le sens horaire, la roue boucle du bloc 13 au bloc 0</text>')

# act bands
for i, (name, col) in enumerate(acts):
    ks = [b[0] for b in blocks if b[2] == i]
    t1, t2 = theta(ks[0]) - 8, theta(ks[-1]) + 8
    x1, y1 = pt(t1, R)
    x2, y2 = pt(t2, R)
    large = 1 if (t2 - t1) > 180 else 0
    a(f'<path d="M{f(x1)} {f(y1)} A{R} {R} 0 {large} 1 {f(x2)} {f(y2)}" fill="none" stroke="{col}" stroke-opacity="0.15" stroke-width="64" stroke-linecap="round"/>')

# thematic threads (chords) drawn under the hub
chords = [
    (1, 7, 0.98, "état global révélé"),
    (1, 11, 0.60, "mutation relue"),
    (1, 4, 0.60, "valeur limite"),
    (8, 10, 0.60, "justifié par le test"),
    (8, 12, 0.55, "Repository = port"),
    (5, 9, 0.55, "cohésion et couplage"),
    (13, 1, 0.55, "mesurer à nouveau"),
    (13, 6, 1.0, "couplage chiffré"),
]
pills = []
for k1, k2, rcf, label in chords:
    t1, t2 = theta(k1), theta(k2)
    d = (t2 - t1) % 360
    if d > 180:
        d -= 360
    tm = t1 + d / 2
    cxp, cyp = pt(tm, rcf * R)
    x1, y1 = pt(t1, R)
    x2, y2 = pt(t2, R)
    a(f'<path d="M{f(x1)} {f(y1)} Q{f(cxp)} {f(cyp)} {f(x2)} {f(y2)}" fill="none" stroke="#7a86a8" stroke-width="1.8" stroke-dasharray="6 5" stroke-linecap="round"/>')
    mx = 0.25 * x1 + 0.5 * cxp + 0.25 * x2
    my = 0.25 * y1 + 0.5 * cyp + 0.25 * y2
    pills.append((mx, my, chr(65 + len(pills))))

# ring thread, one arc per consecutive pair, coloured by source act
for k in range(14):
    col = acts[blocks[k][2]][1]
    t1, t2 = theta(k), theta(k + 1)
    x1, y1 = pt(t1, R)
    x2, y2 = pt(t2, R)
    a(f'<path d="M{f(x1)} {f(y1)} A{R} {R} 0 0 1 {f(x2)} {f(y2)}" fill="none" stroke="{col}" stroke-width="3.5" stroke-linecap="round"/>')
    tm = (t1 + t2) / 2
    mx, my = pt(tm, R)
    ang = math.radians(tm)
    tx, ty = -math.sin(ang), math.cos(ang)       # clockwise tangent
    nx, ny = math.cos(ang), math.sin(ang)        # outward normal
    s = 8
    p1 = (mx + tx * s, my + ty * s)
    p2 = (mx - tx * s * 0.6 + nx * s * 0.8, my - ty * s * 0.6 + ny * s * 0.8)
    p3 = (mx - tx * s * 0.6 - nx * s * 0.8, my - ty * s * 0.6 - ny * s * 0.8)
    a(f'<polygon points="{f(p1[0])},{f(p1[1])} {f(p2[0])},{f(p2[1])} {f(p3[0])},{f(p3[1])}" fill="{col}"/>')

# hub
a(f'<circle cx="{CX}" cy="{CY}" r="98" fill="url(#hub)" filter="url(#shadow)"/>')
a(f'<text x="{CX}" y="{CY-26}" font-size="18" font-weight="700" fill="#ffffff" text-anchor="middle">bookai-python</text>')
for i, line in enumerate(["Du test de mutation", "à l'architecture", "hexagonale"]):
    a(f'<text x="{CX}" y="{CY-3+i*16}" font-size="12" fill="#ffffff" fill-opacity="0.92" text-anchor="middle">{line}</text>')
a(f'<text x="{CX}" y="{CY+64}" font-size="11" fill="#ffffff" fill-opacity="0.75" text-anchor="middle">14 blocs · 6 actes</text>')

# letter badges on thematic threads
for mx, my, letter in pills:
    a(f'<circle cx="{f(mx)}" cy="{f(my)}" r="11" fill="#ffffff" stroke="#7a86a8" stroke-width="1.5"/>')
    a(f'<text x="{f(mx)}" y="{f(my+4.5)}" font-size="13" font-weight="700" fill="#3a4666" text-anchor="middle">{letter}</text>')

# thread legend below the wheel
a('<text x="40" y="962" font-size="13" font-weight="700" fill="#1e2a4a">Fils thématiques</text>')
for n, (k1, k2, rcf, label) in enumerate(chords):
    col, row = divmod(n, 4)
    x0, y0 = 40 + col * 440, 988 + row * 24
    a(f'<circle cx="{x0+11}" cy="{y0-4}" r="10" fill="#ffffff" stroke="#7a86a8" stroke-width="1.5"/>')
    a(f'<text x="{x0+11}" y="{y0+0.5}" font-size="12" font-weight="700" fill="#3a4666" text-anchor="middle">{chr(65+n)}</text>')
    a(f'<text x="{x0+30}" y="{y0}" font-size="13" fill="#1e2a4a">{label} <tspan fill="#5b6785">(blocs {k1} et {k2})</tspan></text>')

# nodes and labels
for k, lines, ai in blocks:
    col = acts[ai][1]
    t = theta(k)
    x, y = pt(t, R)
    a(f'<circle cx="{f(x)}" cy="{f(y)}" r="{NODE_R}" fill="{col}" stroke="#ffffff" stroke-width="4" filter="url(#shadow)"/>')
    a(f'<text x="{f(x)}" y="{f(y+5.5)}" font-size="15" font-weight="700" fill="#ffffff" text-anchor="middle">{k}</text>')
    lx, ly = pt(t, R + 44)
    c = math.cos(math.radians(t))
    s = math.sin(math.radians(t))
    n = len(lines)
    if c > 0.3:
        anchor, y0 = "start", ly - (n - 1) * 8 + 4.5
        lx += 0
    elif c < -0.3:
        anchor, y0 = "end", ly - (n - 1) * 8 + 4.5
    else:
        anchor = "middle"
        y0 = ly - (n - 1) * 16 - 2 if s < 0 else ly + 8
    for i, line in enumerate(lines):
        a(f'<text x="{f(lx)}" y="{f(y0+i*16)}" font-size="13.5" fill="#1e2a4a" text-anchor="{anchor}">{line}</text>')

# legend
a('<g transform="translate(0,150)">')
lx0, ly0 = 40, 952
widths = [150, 215, 175, 150, 195]
x = lx0
for (name, col), w in zip(acts, widths):
    a(f'<rect x="{x}" y="{ly0-11}" width="14" height="14" rx="4" fill="{col}"/>')
    a(f'<text x="{x+22}" y="{ly0}" font-size="12.5" fill="#1e2a4a">{name}</text>')
    x += w + 40
x6, c6 = 560, acts[5]
a(f'<rect x="{x6}" y="{982-8}" width="14" height="14" rx="4" fill="{c6[1]}"/>')
a(f'<text x="{x6+22}" y="986" font-size="12.5" fill="#1e2a4a">{c6[0]}</text>')
a(f'<line x1="40" y1="982" x2="80" y2="982" stroke="#5b6785" stroke-width="3.5" stroke-linecap="round"/>')
a(f'<polygon points="68,977 78,982 68,987" fill="#5b6785"/>')
a(f'<text x="92" y="986" font-size="12.5" fill="#1e2a4a">ordre du cours</text>')
a(f'<line x1="250" y1="982" x2="290" y2="982" stroke="#7a86a8" stroke-width="1.8" stroke-dasharray="6 5" stroke-linecap="round"/>')
a(f'<text x="302" y="986" font-size="12.5" fill="#1e2a4a">fil thématique entre deux blocs</text>')
a('</g>')
a('</svg>')

open(OUT, "w", encoding="utf-8").write("\n".join(o) + "\n")
print("ok", OUT)
