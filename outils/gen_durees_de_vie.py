# Génère durees-de-vie.svg (schéma des durées de vie : singleton, scoped, transient).
# Usage : python3 -I outils/gen_durees_de_vie.py durees-de-vie.svg
import sys

OUT = sys.argv[1]
W, H = 1040, 700
RED, BLUE, GREY, INK = "#c92a2a", "#3b5bdb", "#495057", "#1e2a4a"
COLS = [("Contrôleur", 400, "#fff3bf", "#e8b923"), ("Objet A", 600, "#e5dbff", "#9775fa"),
        ("Objet B", 780, "#e5dbff", "#9775fa"), ("Objet N", 960, "#e5dbff", "#9775fa")]
o = []
a = o.append
a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" font-family="\'Helvetica Neue\', Arial, sans-serif" '
  'aria-label="Durées de vie d\'un objet injecté : le journal singleton est créé une fois au démarrage, la connexion scoped (contexte de base de données) une fois par requête HTTP, l\'objet transient à chaque injection.">')
a('<title>Durées de vie : singleton, scoped, transient</title>')
a('<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="#5b6785"/></marker></defs>')
a(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')
a(f'<text x="{W/2}" y="40" font-size="26" font-weight="700" fill="{INK}" text-anchor="middle">Durées de vie des objets injectés</text>')

# summary table
a('<rect x="30" y="70" width="290" height="30" fill="#3b5bdb"/>')
a('<text x="45" y="91" font-size="14" font-weight="700" fill="#fff">Durée de vie</text><text x="150" y="91" font-size="14" font-weight="700" fill="#fff">Dans bookai</text>')
for i, (l, s, c) in enumerate([("Singleton", "Journal (logger)", RED), ("Scoped", "Connexion (contexte BD)", BLUE), ("Transient", "Objet sans état", GREY)]):
    y = 100 + i * 30
    a(f'<rect x="30" y="{y}" width="290" height="30" fill="#f8f9fc" stroke="#d0d6e6"/>')
    a(f'<circle cx="46" cy="{y+15}" r="5" fill="{c}"/>')
    a(f'<text x="58" y="{y+20}" font-size="14" fill="{INK}">{l}</text><text x="150" y="{y+20}" font-size="13" fill="{INK}">{s}</text>')
a(f'<text x="385" y="86" font-size="13" fill="#5b6785">Le conteneur décide quand créer chaque objet.</text>')
a(f'<text x="385" y="106" font-size="13" fill="#5b6785">Le domaine ignore ce choix : il reçoit ses dépendances.</text>')

# columns
for name, x, fill, stroke in COLS:
    a(f'<rect x="{x-65}" y="150" width="130" height="30" rx="7" fill="{fill}" stroke="{stroke}"/>')
    a(f'<text x="{x}" y="170" font-size="13" font-weight="600" fill="{INK}" text-anchor="middle">{name}</text>')
    a(f'<line x1="{x}" y1="182" x2="{x}" y2="{H-20}" stroke="#adb5bd" stroke-dasharray="7 6"/>')

def new(x, y, c):
    a(f'<rect x="{x}" y="{y}" width="44" height="22" rx="5" fill="#fff" stroke="{c}" stroke-width="1.5"/>')
    a(f'<text x="{x+22}" y="{y+15}" font-size="12" font-weight="700" fill="{c}" text-anchor="middle">NEW</text>')

def label(x, y, w, t, c, fill):
    a(f'<rect x="{x}" y="{y}" width="{w}" height="22" rx="4" fill="{fill}" stroke="{c}" stroke-opacity="0.5"/>')
    a(f'<text x="{x+8}" y="{y+15}" font-size="12" fill="{INK}">{t}</text>')

def pill(y, h, t, c, fill):
    a(f'<rect x="30" y="{y}" width="150" height="{h}" rx="10" fill="{fill}" stroke="{c}" stroke-width="1.5"/>')
    for i, line in enumerate(t):
        a(f'<text x="105" y="{y+h/2+4-(len(t)-1)*8+i*16}" font-size="13" font-weight="600" fill="{INK}" text-anchor="middle">{line}</text>')

# singleton
y = 235
pill(y-22, 44, ["Journal", "(Singleton)"], RED, "#ffe3e3")
new(200, y-30, RED)
a(f'<line x1="200" y1="{y}" x2="{W-10}" y2="{y}" stroke="{RED}" stroke-width="4"/>')
label(200, y+6, 215, "Créée au démarrage de l'application", RED, "#ffe3e3")

for n, y0 in ((1, 290), (2, 495)):
    a(f'<line x1="248" y1="{y0}" x2="248" y2="{y0+170}" stroke="{INK}" stroke-width="4"/>')
    a(f'<line x1="238" y1="{y0}" x2="258" y2="{y0}" stroke="{INK}" stroke-width="4"/><line x1="238" y1="{y0+170}" x2="258" y2="{y0+170}" stroke="{INK}" stroke-width="4"/>')
    a(f'<text x="230" y="{y0+90}" font-size="14" font-weight="600" fill="{INK}" text-anchor="end" transform="rotate(-90 230 {y0+90})">Requête {n}</text>')
    ys = y0 + 40
    pill(ys-22, 44, ["Contexte BD", "(Scoped)"], BLUE, "#dbe4ff")
    new(270, ys-30, BLUE)
    a(f'<line x1="270" y1="{ys}" x2="{W-10}" y2="{ys}" stroke="{BLUE}" stroke-width="4"/>')
    label(270, ys+6, 290, "Créé à chaque requête HTTP, fermé avec elle", BLUE, "#dbe4ff")
    yt = y0 + 125
    pill(yt-22, 44, ["Objet sans état", "(Transient)"], GREY, "#f1f3f5")
    for _, x, _, _ in COLS:
        new(x-62, yt-32, GREY)
        a(f'<line x1="{x-62}" y1="{yt}" x2="{x+62}" y2="{yt}" stroke="{GREY}" stroke-width="4"/>')

a(f'<text x="{W/2}" y="{H-4}" font-size="12" fill="#5b6785" text-anchor="middle">NEW : instanciation par le conteneur. Une ligne continue : l\'objet reste vivant et partagé.</text>')
a('</svg>')
open(OUT, "w", encoding="utf-8").write("\n".join(o) + "\n")
print("ok", OUT)
