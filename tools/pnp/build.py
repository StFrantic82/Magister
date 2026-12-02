#!/usr/bin/env python3
"""Print and play de Magister (A4, recto-verso bord long) : python3 build.py out.pdf"""
import json, os, sys, io
from PIL import Image
from reportlab import rl_config
rl_config.useA85 = 0
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

M = '/home/claude/magister/'
U = '/mnt/user-data/uploads/'
G = '/home/claude/pnp/gen/'
F = '/usr/share/fonts/truetype/google-fonts/ofl/cardo/'
pdfmetrics.registerFont(TTFont('Cardo', F + 'Cardo-Regular.ttf'))
pdfmetrics.registerFont(TTFont('CardoB', F + 'Cardo-Bold.ttf'))
pdfmetrics.registerFont(TTFont('CardoI', F + 'Cardo-Italic.ttf'))
MATCH = json.load(open('/home/claude/pnp/match.json'))
PW, PH = 210 * mm, 297 * mm
WINE = (0.36, 0.10, 0.10)
CACHE = {}

def src(app_path):
    """Visuel le plus net disponible : fichier HD envoyé par l'auteur si on l'a retrouvé, sinon celui de l'app."""
    if app_path.startswith('rect/5'):   # tuiles 5a/5b propres envoyées le 02/12/2026
        return G + 'rect_' + app_path[5:7] + '_hd.png'
    m = MATCH.get(app_path)
    if m and m[0] < 30 and not app_path.startswith(('rect/5', 'tok/playerboard')):
        return U + m[1]
    return M + app_path

def reader(path, rot=0):
    key = (path, rot)
    if key not in CACHE:
        im = Image.open(path)
        im = im.convert('RGBA') if im.mode in ('RGBA', 'LA', 'P') else im.convert('RGB')
        if rot: im = im.rotate(rot, expand=True)
        b = io.BytesIO()
        if im.mode == 'RGBA' and im.getextrema()[3][0] < 255:
            im.save(b, 'PNG', optimize=True)
        else:
            im.convert('RGB').save(b, 'JPEG', quality=88, subsampling=0)
        b.seek(0); CACHE[key] = (ImageReader(b), im.size)
    return CACHE[key]

class Doc:
    def __init__(self, out):
        self.c = canvas.Canvas(out, pagesize=(PW, PH))
        self.c.setTitle('Magister — Print and Play'); self.c.setAuthor('Mosaic Studio')
        self.n = 0
    def page(self, title=None, sub=None, landscape=False):
        if self.n: self.c.showPage()
        self.n += 1
        w, h = (PH, PW) if landscape else (PW, PH)
        self.c.setPageSize((w, h)); self.w, self.h = w, h
        if title:
            self.c.setFillColorRGB(*WINE); self.c.setFont('CardoB', 11)
            self.c.drawString(10 * mm, h - 7 * mm, title)
            if sub:
                self.c.setFont('CardoI', 8.5); self.c.setFillColorRGB(.3, .25, .2)
                self.c.drawRightString(w - 10 * mm, h - 7 * mm, sub)
        self.c.setFont('Cardo', 7); self.c.setFillColorRGB(.45, .4, .35)
        self.c.drawCentredString(w / 2, 4 * mm, f'Magister · Print and Play · {self.n}')
    def img(self, path, x, y, w, h, rot=0):
        if isinstance(path, tuple):   # ('fit', chemin, couleur de fond) : image centrée sans déformation
            _, p, bg = path; r, (iw, ih) = reader(p)
            self.c.setFillColorRGB(*bg); self.c.roundRect(x, y, w, h, 1.2 * mm, stroke=0, fill=1)
            s = min(w / iw, h / ih); dw, dh = iw * s, ih * s
            self.c.drawImage(r, x + (w - dw) / 2, y + (h - dh) / 2, dw, dh, mask='auto'); return
        r, _ = reader(path, rot)
        self.c.drawImage(r, x, y, w, h, mask='auto')
    def marks(self, xs, ys, x0, x1, y0, y1):
        """Repères de coupe en bordure de grille (hors des visuels)."""
        c = self.c; c.setStrokeColorRGB(.2, .2, .2); c.setLineWidth(.25)
        L = 4 * mm
        for x in xs:
            c.line(x, y1 + 1 * mm, x, y1 + 1 * mm + L); c.line(x, y0 - 1 * mm, x, y0 - 1 * mm - L)
        for y in ys:
            c.line(x0 - 1 * mm, y, x0 - 1 * mm - L, y); c.line(x1 + 1 * mm, y, x1 + 1 * mm + L, y)

def grid_pages(doc, items, w, h, title, sub, gap=0, backs=True, top=14):
    """items : liste (recto, verso|None). Pages recto puis verso miroir (impression recto-verso bord long)."""
    W, H = w * mm, h * mm; g = gap * mm
    cols = int((PW - 20 * mm + g) // (W + g)); rows = int((PH - (top + 12) * mm + g) // (H + g))
    per = cols * rows
    for p0 in range(0, len(items), per):
        chunk = items[p0:p0 + per]
        gw = cols * W + (cols - 1) * g; gh = rows * H + (rows - 1) * g
        x0 = (PW - gw) / 2; ytop = PH - top * mm - (PH - (top + 12) * mm - gh) / 2
        n_rows = (len(chunk) + cols - 1) // cols
        for side in ('front', 'back'):
            if side == 'back' and (not backs or all(b is None for _, b in chunk)):
                continue
            doc.page(title + (' — verso' if side == 'back' else ''), sub)
            for i, (f, b) in enumerate(chunk):
                r, cidx = divmod(i, cols)
                if side == 'back': cidx = cols - 1 - cidx
                x = x0 + cidx * (W + g); y = ytop - (r + 1) * H - r * g
                p = f if side == 'front' else b
                if p: doc.img(p, x, y, W, H)
            xs = sorted({x0 + k * (W + g) for k in range(cols)} | {x0 + k * (W + g) + W for k in range(cols)})
            ys = sorted({ytop - k * (H + g) for k in range(n_rows)} | {ytop - k * (H + g) - H for k in range(n_rows)})
            doc.marks(xs, ys, x0, x0 + gw, ytop - n_rows * H - (n_rows - 1) * g, ytop)

def sheet_pages(doc, imgs, w, h, title, sub, cols=4, rows=2):
    """Planches simples en A4 paysage (sans verso), cartes jointives avec repères de coupe."""
    W, H = w * mm, h * mm; per = cols * rows
    for p0 in range(0, len(imgs), per):
        chunk = imgs[p0:p0 + per]
        doc.page(title, sub, landscape=True)
        gw, gh = cols * W, rows * H; x0 = (doc.w - gw) / 2; ytop = (doc.h + gh) / 2 - 3 * mm
        for i, p in enumerate(chunk):
            r, ci = divmod(i, cols); doc.img(p, x0 + ci * W, ytop - (r + 1) * H, W, H)
        doc.marks([x0 + k * W for k in range(cols + 1)], [ytop - k * H for k in range(rows + 1)], x0, x0 + gw, ytop - gh, ytop)

def mixed_page(doc, groups, title, sub):
    """Plusieurs petits éléments sur une même planche : groups = [(items, w, h, gap, label)], recto puis verso miroir."""
    placed = []; y = PH - 16 * mm
    for items, w, h, gap, label in groups:
        W, H, g = w * mm, h * mm, gap * mm
        cols = int((PW - 20 * mm + g) // (W + g))
        rows = (len(items) + cols - 1) // cols
        gw = min(len(items), cols) * W + (min(len(items), cols) - 1) * g; x0 = (PW - gw) / 2
        y -= 6 * mm
        placed.append(('label', label, y + 1.5 * mm))
        for i, (f, b) in enumerate(items):
            r, ci = divmod(i, cols)
            placed.append(('item', f, b, x0, ci, W, H, g, y - (r + 1) * H - r * g, gw))
        y -= rows * H + (rows - 1) * g + 3 * mm
    assert y > 10 * mm, (title, y / mm)
    for side in ('front', 'back'):
        if side == 'back' and all(p[0] == 'label' or p[2] is None for p in placed):
            continue
        doc.page(title + (' — verso' if side == 'back' else ''), sub)
        for p in placed:
            if p[0] == 'label':
                doc.c.setFont('CardoI', 8); doc.c.setFillColorRGB(.35, .3, .25)
                doc.c.drawString(10 * mm, p[2], p[1]); continue
            _, f, b, x0, ci, W, H, g, yy, gw = p
            img = f if side == 'front' else b
            if side == 'back':
                x = PW - (x0 + ci * (W + g)) - W
            else:
                x = x0 + ci * (W + g)
            if img: doc.img(img, x, yy, W, H)
            if side == 'front' or b:
                c = doc.c; c.setStrokeColorRGB(.55, .5, .45); c.setLineWidth(.2); c.setDash(1, 1.5)
                c.rect(x - .4 * mm, yy - .4 * mm, W + .8 * mm, H + .8 * mm); c.setDash()

def tiled_board(doc, path, total_w_mm, title, sub, landscape=True, ncol=2, nrow=2, overlap=8):
    """Grande image découpée sur plusieurs A4, avec recouvrement pour le collage."""
    im = Image.open(path).convert('RGB'); iw, ih = im.size
    total_h_mm = total_w_mm * ih / iw
    pw, ph = (277, 190) if landscape else (190, 277)
    tile_w = (total_w_mm + (ncol - 1) * overlap) / ncol; tile_h = (total_h_mm + (nrow - 1) * overlap) / nrow
    assert tile_w <= pw + .01 and tile_h <= ph + .01, (tile_w, tile_h)
    pxmm = iw / total_w_mm
    for r in range(nrow):
        for cidx in range(ncol):
            x_mm = cidx * (tile_w - overlap); y_mm = r * (tile_h - overlap)
            box = (round(x_mm * pxmm), round(y_mm * pxmm), round(min(iw, (x_mm + tile_w) * pxmm)), round(min(ih, (y_mm + tile_h) * pxmm)))
            crop = im.crop(box); b = io.BytesIO(); crop.save(b, 'JPEG', quality=90, subsampling=0); b.seek(0)
            doc.page(f'{title} — partie {r * ncol + cidx + 1}/{ncol * nrow} (rangée {r + 1}, colonne {cidx + 1})', sub, landscape=landscape)
            wmm = (box[2] - box[0]) / pxmm; hmm = (box[3] - box[1]) / pxmm
            x = (doc.w - wmm * mm) / 2; y = (doc.h - hmm * mm) / 2 - 2 * mm
            doc.c.drawImage(ImageReader(b), x, y, wmm * mm, hmm * mm)
            c = doc.c; c.setStrokeColorRGB(.6, .1, .1); c.setLineWidth(.3); c.setDash(2, 2)
            if cidx > 0: c.line(x + overlap * mm, y, x + overlap * mm, y + hmm * mm)
            if r > 0: c.line(x, y + hmm * mm - overlap * mm, x + wmm * mm, y + hmm * mm - overlap * mm)
            c.setDash()

def cover(doc):
    doc.page()
    c = doc.c
    doc.img(M + 'tok/cover.webp', 55 * mm, 150 * mm, 100 * mm, 140 * mm)
    c.setFillColorRGB(*WINE); c.setFont('CardoB', 24); c.drawCentredString(PW / 2, 138 * mm, 'Print and Play')
    c.setFont('CardoI', 11); c.setFillColorRGB(.25, .2, .15)
    c.drawCentredString(PW / 2, 131 * mm, 'Flaminia Brasini, Virginio Gigli & Marco Pranzo · Mosaic Studio · 2 à 4 joueurs')
    lines = [
        ('CardoB', 'Impression'),
        ('Cardo', 'Format A4, à 100 % (« taille réelle », sans ajustement à la page). Papier épais ou carte 250 g recommandés.'),
        ('Cardo', 'Cartes Personnage : 1 page par niveau pour les dos (à imprimer autant que nécessaire ou au verso des planches).'),
        ('Cardo', 'Autres éléments : les pages « verso » suivent leur page recto (recto-verso, retournement sur le bord long).'),
        ('Cardo', 'Sans recto-verso : imprimez recto et verso séparément puis collez-les dos à dos avant de découper.'),
        ('Cardo', 'Repères de coupe : traits en marge pour les cartes, pointillés autour des tuiles et jetons.'),
        ('Cardo', 'Plateau principal : 4 feuilles à assembler (pointillés rouges = recouvrement). Plateaux joueur : imprimer la page 2 fois.'),
        ('CardoB', 'Contenu'),
        ('Cardo', '1 plateau principal · 4 plateaux joueur · 80 cartes Personnage (16 de départ, 16 de niveau 2, 48 de niveau 3)'),
        ('Cardo', '24 cartes Livre · 10 tuiles Recteur · 4 tuiles Objectif Émérite (recto-verso) · 9 tuiles Voyage · 24 tuiles Ville'),
        ('Cardo', '10 jetons Lettre · 12 jetons PV Émérite (4 × 2 PV, 8 × 1 PV) · 4 jetons Bologne · 4 jetons Constantinople'),
        ('Cardo', '12 Voyageurs (3 par joueur) · 40 jetons Pièce et 40 jetons Influence (valeur 1).'),
        ('CardoB', 'À savoir'),
        ('Cardo', 'Version 1 du jeu (fin à 6 PV). La règle se télécharge séparément depuis la page d’accueil de l’application.'),
        ('Cardo', 'Visuels de prototype : la plupart sont nets (cartes ≈ 300 dpi) ; le plateau principal et les petits jetons'),
        ('Cardo', 'le sont moins (≈ 110–140 dpi) en attendant les fichiers d’impression définitifs.'),
        ('CardoB', 'Printing (EN)'),
        ('Cardo', 'A4 at 100 % scale. Back pages follow their front page: print double-sided, flip on long edge,'),
        ('Cardo', 'or print them separately and glue back to back before cutting. The main board spans 4 sheets to glue together.'),
    ]
    y = 118 * mm
    for f, s in lines:
        if f == 'CardoB': y -= 2.5 * mm; c.setFillColorRGB(*WINE); c.setFont('CardoB', 11.5)
        else: c.setFillColorRGB(.15, .12, .1); c.setFont('Cardo', 9.6)
        c.drawString(18 * mm, y, s); y -= 5.2 * mm

def main(out):
    doc = Doc(out)
    cover(doc)
    # Plateau principal : 4 A4 paysage, largeur totale 540 mm (arches ≈ 61 mm pour des cartes de 54 mm de large)
    tiled_board(doc, src('tok/board.webp'), 540, 'Plateau principal', 'à assembler : coller sur les pointillés rouges')
    # Plateaux joueur : une page de 2 plateaux (≈ 25,8 cm de haut), à imprimer 2 fois pour 4 joueurs
    pbh = 258; pbw = round(pbh * 1064 / 3048, 1)
    pb = '/home/claude/pnp/playerboard_hd.jpg'
    doc.page('Plateaux joueur', f'2 plateaux · {pbw} × {pbh} mm · imprimer cette page 2 fois pour 4 joueurs')
    for j in range(2):
        x = (PW - 2 * pbw * mm - 8 * mm) / 2 + j * (pbw * mm + 8 * mm); y = (PH - pbh * mm) / 2 - 3 * mm
        doc.img(pb, x, y, pbw * mm, pbh * mm)
        c = doc.c; c.setStrokeColorRGB(.55, .5, .45); c.setLineWidth(.2); c.setDash(1, 1.5)
        c.rect(x - .5 * mm, y - .5 * mm, pbw * mm + 1 * mm, pbh * mm + 1 * mm); c.setDash()
    # Cartes Personnage : 8 par page A4 paysage, groupées par niveau ; dos à part (1 page par niveau)
    DECK2 = [17, 18, 19, 20, 33, 34, 35, 36, 49, 50, 51, 52, 65, 66, 67, 68]
    lv1 = list(range(1, 17)); lv2 = DECK2; lv3 = [i for i in range(17, 81) if i not in DECK2]
    for name, ids in [('niveau 1 (Personnages de départ)', lv1), ('niveau 2', lv2), ('niveau 3', lv3)]:
        sheet_pages(doc, [src(f'cards/{i}.webp') for i in ids], 54, 80, f'Cartes Personnage — {name}', f'{len(ids)} cartes · 54 × 80 mm')
    for k, name in [('1', 'niveau 1'), ('2', 'niveau 2'), ('3', 'niveau 3')]:
        sheet_pages(doc, [M + f'cards/back{k}.webp'] * 8, 54, 80, f'Dos des cartes Personnage — {name}', 'imprimer autant de fois que nécessaire (8 dos par page)')
    # Livres
    books = [(src(f'book/{i}.webp'), M + 'book/back.webp') for i in range(1, 25)]
    grid_pages(doc, books, 41, 63, 'Cartes Livre', '24 cartes · 41 × 63 mm')
    # Tuiles : Recteurs, Objectifs (recto-verso), Voyage
    rect = [(src(f'rect/{k}.webp'), src('rect/back.webp')) for k in ['1a', '1b', '2a', '2b', '3a', '3b', '4a', '4b', '5a', '5b']]
    obj = [(src(f'obj/{a}1.webp'), src(f'obj/{a}2.webp')) for a in 'ABCD']
    cn = ['ita', 'fra', 'eng', 'por', 'spa', 'ger', 'byz', 'mor', 'slk']
    jour = [(M + f'tok/country_{c}.webp', M + 'tok/country_back.webp') for c in cn]
    mixed_page(doc, [(rect, 35, 50.4, 3, '10 tuiles Recteur (35 × 50 mm)'),
                     (obj, 44, 40.3, 3, '4 tuiles Objectif Émérite, recto-verso (44 × 40 mm)')],
               'Tuiles Recteur et Objectif', 'découper sur les pointillés')
    # Villes
    D = json.load(open('/tmp/cities.json'))
    CI = {'ITA': 'ita', 'FRA': 'fra', 'ENG': 'eng', 'POR': 'por', 'SPA': 'spa', 'GER': 'ger', 'BYZ': 'byz', 'MOR': 'mor', 'SLK': 'slk'}
    cities = []
    for k, n, c, *_ in D:
        b = M + f'city/{CI[k]}_{n}_back.webp'
        if not os.path.exists(b): b = G + f'{CI[k]}_{n}_back.png'
        cities.append((src(f'city/{c}.webp'), ('fit', b, (242/255, 224/255, 196/255))))
    grid_pages(doc, cities, 32, 44.9, 'Tuiles Ville', '24 tuiles · 32 × 45 mm', gap=3)
    # Jetons
    lets = [(M + f'let/{k}.webp', M + 'let/back.webp') for k in ['c2', 'i2', 'book', 'promo', 'mv2', 'arch', 'mus', 'pai', 'scu', 'thea']]
    vps = [(M + 'tok/vp2.webp', M + 'tok/vp_back.webp')] * 4 + [(M + 'tok/vp1.webp', M + 'tok/vp_back.webp')] * 8
    bol = [(M + 'tok/bologna_back.webp', G + 'vp1sq.png')] * 4
    con = [(M + f'tok/const_{t}.webp', G + 'vp1sq.png') for t in ['artist', 'merchant', 'noble', 'religious']]
    mixed_page(doc, [(jour, 25, 29.5, 3, '9 tuiles Voyage (25 × 30 mm)'),
                     (lets, 30, 25, 3, '10 jetons Lettre (30 × 25 mm)'),
                     (vps, 28, 20.3, 3, '12 jetons PV Émérite : 4 × 2 PV et 8 × 1 PV (28 × 20 mm)'),
                     (bol + con, 20, 20, 3, '4 jetons Bologne et 4 jetons Constantinople, verso 1 PV (20 × 20 mm)')],
               'Tuiles Voyage et jetons', 'découper sur les pointillés')
    trav = []
    for k in range(4): trav += [(G + f'trav_{k}.png', G + f'trav_{k}.png')] * 3
    coins = [(M + 'ic/coin.png', None)] * 40; infl = [(M + 'ic/infl.png', None)] * 40
    mixed_page(doc, [(trav, 20, 18.4, 4, '12 Voyageurs, 3 par joueur (à coller sur carton ; à plier en chevalet ou à poser à plat)'),
                     (coins, 16, 16.3, 2.5, '40 jetons Pièce (valeur 1)'),
                     (infl, 16, 16.4, 2.5, '40 jetons Influence (valeur 1)')],
               'Voyageurs, Pièces et Influence', 'découper sur les pointillés')
    doc.c.save()
    print('pages', doc.n)

if __name__ == '__main__':
    main(sys.argv[1])
