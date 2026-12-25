# Lecture du quadrillage d'un tableau dans un PDF imprimé par Chrome (essais 20 et 21).
# Chrome dessine chaque trait de tableau comme un rectangle plein, noir, de l'épaisseur du trait (1 point = 0,26 mm, 2 points = 0,53 mm).
# quadrillage(chemin) rend, pour chaque page, ce que l'on voit sur le papier :
#   'table'     : (gauche, droite, haut, bas) du tableau, en mm depuis le coin du papier ;
#   'h'         : les traits horizontaux qui traversent tout le tableau, de haut en bas : [(hauteur en mm, épaisseur en mm), ...] ;
#   'colonnes'  : le nombre de colonnes (traits verticaux moins un) ;
#   'coupures'  : le nombre de trous dans les traits verticaux entre le haut et le bas du tableau (0 = ils descendent d'un seul tenant).
import pdfplumber

U = 25.4 / 72

def _traits(pg):
    H, V = [], []
    for r in pg.rects:
        l, h = float(r['width']) * U, float(r['height']) * U
        if not r.get('fill') or tuple(r.get('non_stroking_color') or ()) != (0.0, 0.0, 0.0) or min(l, h) > 0.9: continue
        x, y0 = float(r['x0']) * U, float(r['top']) * U
        (H if l > h else V).append((x, y0, l, h))
    return H, V

def _groupes(valeurs, pas=0.45):
    """Regroupe des positions proches (un même trait, dessiné case par case)."""
    g = []
    for v in sorted(valeurs):
        if g and v - g[-1][-1] <= pas: g[-1].append(v)
        else: g.append([v])
    return g

def quadrillage(chemin):
    pages = []
    with pdfplumber.open(chemin) as pdf:
        for pg in pdf.pages:
            H, V = _traits(pg)
            # traits verticaux : une position par colonne ; on ne garde que ceux d'un tableau (au moins 10 mm de haut au total)
            cols = []
            for g in _groupes([v[0] for v in V]):
                seg = sorted([(v[1], v[1] + v[3]) for v in V if g[0] - 0.01 <= v[0] <= g[-1] + 0.01])
                if sum(b - a for a, b in seg) >= 10: cols.append((sum(g) / len(g), seg))
            if len(cols) < 2:
                pages.append({'table': None, 'h': [], 'colonnes': 0, 'coupures': 0}); continue
            gauche, droite = cols[0][0], cols[-1][0]
            haut, bas = min(s[0][0] for _, s in cols), max(s[-1][1] for _, s in cols)
            # traits horizontaux : ceux dont les morceaux couvrent au moins 95 % de la largeur du tableau
            h, bandes = [], []
            dans = [t for t in H if haut - 0.4 <= t[1] <= bas + 0.4 and t[0] >= gauche - 0.6 and t[0] + t[2] <= droite + 1.2]
            for g in _groupes([t[1] for t in dans], pas=0.2):
                morceaux = [t for t in dans if g[0] - 0.01 <= t[1] <= g[-1] + 0.01]
                if sum(t[2] for t in morceaux) >= 0.95 * (droite - gauche):
                    h.append((round(sum(g) / len(g), 1), round(max(t[3] for t in morceaux), 2)))
                    bandes.append((min(t[1] for t in morceaux), max(t[1] + t[3] for t in morceaux)))
            # coupures : un trou dans un trait vertical, entre le haut et le bas du tableau, ailleurs qu'au croisement d'un trait horizontal
            def croisement(a, b): return any(y0 - 0.12 <= a and b <= y1 + 0.12 for y0, y1 in bandes)
            coupures = 0
            for _, seg in cols:
                fin = haut
                for a, b in seg:
                    if a - fin > 0.12 and not croisement(fin, a): coupures += 1
                    fin = max(fin, b)
                if bas - fin > 0.12 and not croisement(fin, bas): coupures += 1
            pages.append({'table': (round(gauche, 1), round(droite, 1), round(haut, 1), round(bas, 1)), 'h': h, 'colonnes': len(cols) - 1, 'coupures': coupures})
    return pages

def partie_vide(q):
    """Hauteur (mm) entre les deux derniers traits horizontaux du tableau : la partie laissée vide sous la dernière ligne saisie."""
    return round(q['h'][-1][0] - q['h'][-2][0], 1) if len(q['h']) >= 2 else 0.0

def epaisseurs(q):
    """Épaisseurs des traits horizontaux, en points d'écran : 1 ou 2."""
    return [2 if e > 0.4 else 1 for _, e in q['h']]
