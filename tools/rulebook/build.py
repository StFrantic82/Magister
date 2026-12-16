#!/usr/bin/env python3
"""Build the designed Magister rulebook HTML for one language: python3 build.py fr|en|it|es"""
import json, re, sys, subprocess
sys.path.insert(0, '/home/claude/rules')
import tr, fr_tr, upd

LANG = sys.argv[1]
EN = json.load(open('/home/claude/rules/runs_en.json'))
I18N = json.loads(subprocess.check_output(['node', '-e', """
global.window={};require('/home/claude/magister/i18n.js');require('/home/claude/magister/i18n2.js');
process.stdout.write(JSON.stringify(window.MAG_I18N))"""]))[LANG]
M = '../magister/'

def t0(i):
    if LANG == 'en': return EN[i]
    if LANG == 'fr': return fr_tr.F[i]
    v = tr.T[i]
    return v[0] if LANG == 'it' else v[1]
DECK_LV = {8, 9, 10, 30, 31, 43}  # paquets de Personnages : niveaux 1/2/3 renommés 0/1/2
def t(i):
    v = upd.apply(i, LANG, t0(i))
    v = re.sub(r'(top right|haut à droite|in alto a destra|arriba a la derecha|superior derecha)', lambda m: {'top right':'top left','haut à droite':'haut à gauche','in alto a destra':'in alto a sinistra','arriba a la derecha':'arriba a la izquierda','superior derecha':'superior izquierda'}[m.group(1).lower()], v, flags=re.I) if i == 44 else v
    if i == 91: v = v.rstrip() + ' ' + ACT_NEW[LANG]
    if i in DECK_LV: v = re.sub(r'(?i)\b(level|niveau|livello|nivel) ([123])\b', lambda m: m.group(1) + ' ' + str(int(m.group(2)) - 1), v)
    return v
ACT_NEW = {
 'en': "If a Student is promoted to Professor during your Activation, it is placed at the right of your Professors and its ability also activates if its ribbon matches the activated type.",
 'fr': "Si un Étudiant est promu Professeur pendant votre Activation, il est placé à droite de vos Professeurs et sa capacité s’active aussi si son ruban correspond au type activé.",
 'it': "Se uno Studente viene promosso Professore durante la tua Attivazione, è posto a destra dei tuoi Professori e anche la sua abilità si attiva se il suo nastrino corrisponde al tipo attivato.",
 'es': "Si un Estudiante asciende a Profesor durante tu Activación, se coloca a la derecha de tus Profesores y su habilidad también se activa si su cinta coincide con el tipo activado.",
}
def nw(k): return upd.new(k, LANG)

def tt(*idx):
    return ''.join(t(i) for i in idx).replace('\t', ' ').strip()

def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

def ico(name, cls='ico'):
    return f'<img class="{cls}" src="{M}ic/{name}.png">'

def img(path, cls='', style=''):
    return f'<img class="{cls}" src="{M}{path}" style="{style}">'

def ic2(name, cls='ico'):
    return f'<img class="{cls}" src="ic2/{name}.png">'
ICT = {
 'fr': {
  'trav': "Voyage sur un parcours précis (mer, plaine ou montagne) : ces déplacements ne peuvent être utilisés que par votre Voyageur de ce parcours.",
  'per': "« Pour chaque » : gagnez ce qui est indiqué en haut pour chaque carte de votre université portant le symbole du dessous (type, niveau ou œuvre d’art), y compris celle-ci.",
  'h_low': "Bannière inférieure",
  'cap': "Activation : activez tous vos Professeurs dont le ruban correspond au type indiqué sous la toque.",
  'cap_any': "Activation au choix : choisissez le type à activer.",
  'promo_low': "Promotion : vous pouvez promouvoir l’une de vos cartes en payant son coût. Sans bannière inférieure, le Personnage ne donne ni Activation ni Promotion.",
  'ribbons': "Rubans du parchemin : la capacité de ce Professeur se déclenche lorsque vous activez l’un des types indiqués.",
  'hire': "Recrutez gratuitement (sans dépenser d’influence) l’un des Personnages aux positions indiquées de la rangée (1° = le premier). Appliquez ses bannières comme d’habitude.",
  'pfree': "Promotion gratuite : promouvez sans payer votre 1er Étudiant (capuche) ou votre 1er Professeur (toque). Sans « 1° », choisissez l’Étudiant à promouvoir.",
  'elim': "Défaussez un autre de vos Étudiants (déjà dans votre université) pour obtenir l’effet indiqué sous la flèche.",
 },
 'en': {
  'trav': "Travel on a specific journey (sea, plain or mountain): these moves can only be used by your Traveler on that journey.",
  'per': "“For each”: gain what is shown on top for each card in your university bearing the symbol below (type, level or Work of Art), including this one.",
  'h_low': "Bottom banner",
  'cap': "Activation: activate all your Professors whose ribbon matches the type shown under the cap.",
  'cap_any': "Activation of your choice: choose the type to activate.",
  'promo_low': "Promotion: you may promote one of your cards by paying its cost. With no bottom banner, the Character gives neither Activation nor Promotion.",
  'ribbons': "Parchment ribbons: this Professor’s ability triggers when you activate one of the types shown.",
  'hire': "Hire for free (without spending Influence) one of the Characters at the positions shown in the row (1° = the first one). Apply its banners as usual.",
  'pfree': "Free promotion: promote at no cost your 1st Student (hood) or your 1st Professor (cap). Without “1°”, choose the Student to promote.",
  'elim': "Discard another of your Students (already in your university) to gain the effect shown below the arrow.",
 },
 'it': {
  'trav': "Viaggio su un percorso preciso (mare, pianura o montagna): questi spostamenti possono essere usati solo dal tuo Viaggiatore su quel percorso.",
  'per': "«Per ogni»: ottieni ciò che è indicato in alto per ogni carta della tua università con il simbolo sottostante (tipo, livello od opera d’arte), compresa questa.",
  'h_low': "Nastro inferiore",
  'cap': "Attivazione: attiva tutti i tuoi Professori il cui nastrino corrisponde al tipo indicato sotto il tocco.",
  'cap_any': "Attivazione a scelta: scegli il tipo da attivare.",
  'promo_low': "Promozione: puoi promuovere una delle tue carte pagandone il costo. Senza nastro inferiore, il Personaggio non dà né Attivazione né Promozione.",
  'ribbons': "Nastrini della pergamena: l’abilità di questo Professore si attiva quando attivi uno dei tipi indicati.",
  'hire': "Recluta gratuitamente (senza spendere influenza) uno dei Personaggi nelle posizioni indicate della fila (1° = il primo). Applica i suoi nastri come al solito.",
  'pfree': "Promozione gratuita: promuovi senza pagare il tuo 1° Studente (cappuccio) o il tuo 1° Professore (tocco). Senza «1°», scegli lo Studente da promuovere.",
  'elim': "Scarta un altro dei tuoi Studenti (già nella tua università) per ottenere l’effetto indicato sotto la freccia.",
 },
 'es': {
  'trav': "Viaje por un recorrido concreto (mar, llanura o montaña): estos movimientos solo puede usarlos tu Viajero de ese recorrido.",
  'per': "«Por cada»: gana lo indicado arriba por cada carta de tu universidad con el símbolo de abajo (tipo, nivel u obra de arte), incluida esta.",
  'h_low': "Banda inferior",
  'cap': "Activación: activa todos tus Profesores cuya cinta coincida con el tipo indicado bajo el birrete.",
  'cap_any': "Activación a elegir: elige el tipo que quieres activar.",
  'promo_low': "Promoción: puedes ascender una de tus cartas pagando su coste. Sin banda inferior, el Personaje no da ni Activación ni Promoción.",
  'ribbons': "Cintas del pergamino: la habilidad de este Profesor se activa cuando activas uno de los tipos indicados.",
  'hire': "Recluta gratis (sin gastar influencia) uno de los Personajes de las posiciones indicadas de la fila (1° = el primero). Aplica sus bandas como de costumbre.",
  'pfree': "Promoción gratuita: asciende sin pagar a tu 1.er Estudiante (capucha) o a tu 1.er Profesor (birrete). Sin «1°», elige el Estudiante que asciendes.",
  'elim': "Descarta otro de tus Estudiantes (ya en tu universidad) para obtener el efecto indicado bajo la flecha.",
 },
}
IC = ICT[LANG]

NO_RECT = []  # Rector tiles removed from the game (keep in step with engine.js)
TYPES = ''.join(ico('t_' + k) for k in 'ANRM')
L = {
 'en': dict(rb='Rulebook', vp='1 VP', ex='Example', opp='Marco', rulesof='Rules of the game',
            meknes=' - Activate the Professor ability of one of your Students.', disc='Discard', costs='Promotion costs'),
 'fr': dict(rb='Règle du jeu', vp='1 PV', ex='Exemple', opp='Marco', rulesof='Règles du jeu',
            meknes=' - Activez la capacité de Professeur de l’un de vos Étudiants.', disc='Défausse', costs='Coûts de promotion'),
 'it': dict(rb='Regolamento', vp='1 PV', ex='Esempio', opp='Marco', rulesof='Regole del gioco',
            meknes=' - Attiva l’abilità da Professore di uno dei tuoi Studenti.', disc='Scarto', costs='Costi di promozione'),
 'es': dict(rb='Reglamento', vp='1 PV', ex='Ejemplo', opp='Marco', rulesof='Reglas del juego',
            meknes=' - Activa la habilidad de Profesor de uno de tus Estudiantes.', disc='Descarte', costs='Costes de promoción'),
}[LANG]

def strip_refs(s):
    # examples refer to numbered call-outs of illustrations that do not exist yet
    return re.sub(r'\s*\(\d\)', '', s)

def ex(text, pics=''):
    return (f'<div class="ex"><div class="exl">{L["ex"]}</div><div class="exb">'
            f'{"<div class=exp>"+pics+"</div>" if pics else ""}<div class="ext">{esc(strip_refs(text))}</div></div></div>')

B = []  # flowing blocks
def add(h): B.append(h)
def brk(): B.append('<div class="brk"></div>')
def h1(s): add(f'<h1>{esc(s)}</h1><div class="orn"></div>')
def h2(s): add(f'<h2>{esc(s)}</h2>')
def p(s, raw=False): add(f'<p>{s if raw else esc(s)}</p>')

# ---------- Goal + components ----------
h1(t(3))
goal = esc(t(4))
add(f'<div class="goal">{goal}</div>')
h2(t(5))
def comp(pics, label, wide=False):
    return f'<div class="it{" wide" if wide else ""}"><div class="pics">{pics}</div><span>{label}</span></div>'
def num(s):  # bold leading number
    s = esc(s.strip())
    return re.sub(r'^(\d+)', r'<b>\1</b>', s)
items = [
    comp(img('tok/board.webp'), num(t(6))),
    comp(img('tok/playerboard.webp', style='max-height:17mm'), num(t(7))),
    comp(img('cards/1.webp') + img('cards/20.webp'), num(t(8)) + '<br>' + num(t(9))),
    comp(img('cards/40.webp'), num(t(10))),
    comp(img('book/5.webp'), num(t(11))),
    comp(img('obj/A1.webp'), num(t(12))),
    comp(img('city/pisa.webp') + img('city/ita_4_back.webp'), num(t(13))),
    comp(img('tok/country_ita.webp', style='max-height:13mm') + img('tok/country_spa.webp', style='max-height:13mm'), num(nw('jt'))),
    comp(img('rect/1a.webp'), num(re.sub(r'^10', str(10-len(NO_RECT)), t(14).strip()))),
    comp(img('let/c2.webp', style='max-height:13mm'), num(t(15))),
    comp(img('tok/vp2.webp', style='max-height:12mm') + img('tok/vp1.webp', style='max-height:12mm'),
         num(t(16).rstrip(' (')) + '<br>(' + esc(t(17).strip().rstrip('+').strip()) + ', ' + esc(t(18).strip().rstrip(')')) + ')'),
    comp(img('tok/bologna_back.webp', style='max-height:12mm'), num(t(19))),
    comp(img('tok/const_noble.webp', style='max-height:12mm'), num(nw('ct'))),
    comp(img('ic/trav.png', style='max-height:12mm'), num(t(20))),
]
add('<div class="comp">' + ''.join(items) + '</div>')
add(f'<div class="compx">{ico("coin")}{ico("infl")} {esc(re.sub(r"^XX ", "", t(21)))} · {esc(re.sub(r"^XX ", "", t(22)))}</div>')

# ---------- Setup ----------
h2(t(23))
steps = [
    esc(t(24)),
    esc(t(25)) + f'<div class="note">{esc(t(26))}{img("tok/bologna_back.webp","ico")}{esc(t(27))}<br>{esc(nw("byz1"))}{img("tok/const_noble.webp","ico")}{esc(nw("byz2"))}</div><div class="note tip">{esc(nw("tip"))}</div>',
    esc(t(28)) + img('let/c2.webp', 'ico') + esc(t(29)),
    esc(t(30)) + img('cards/40.webp', 'ico tall') + esc(t(31)) + img('cards/20.webp', 'ico tall') + esc(t(32)),
    esc(t(33)) + ico('rect') + ' ' + esc(t(34)),
    esc(t(35)) + img('obj/A1.webp', 'ico') + esc(t(36)),
    esc(nw('s7')) + img('tok/vp2.webp', 'ico') + esc(nw('s7b')) + '<ul class="s7">' + ''.join(f'<li>{esc(nw(k))}</li>' for k in ('s7_2', 's7_3', 's7_4')) + '</ul>',
    esc(t(40)) + ico('trav'),
    esc(t(41)) + ico('book') + esc(t(42)),
    esc(t(43)) + img('cards/1.webp', 'ico tall') + esc(t(44)) + '<i>' + esc(t(45)) + '</i>' + esc(t(46)) + '<i>' + esc(t(47)) + '</i>' + esc(t(48)),
    esc(t(49)),
]
for k, s in enumerate(steps, 1):
    add(f'<ol class="steps" start="{k}" style="counter-reset:s {k-1}"><li>{s}</li></ol>')

# ---------- Anatomy ----------
h2(t(51))
add(f'''<div class="anat"><div class="ap">{img("cards/31.webp","big")}</div><ul class="al">
<li><b>1</b> {esc(tt(52))}</li><li><b>2</b> {esc(tt(54))}</li><li><b>3</b> {esc(tt(55))}</li><li><b>4</b> {esc(tt(53))}</li></ul>
<div class="ap">{img("book/24.webp","big")}</div><div><div class="ah">{esc(t(56))}</div><ul class="al">
<li><b>1</b> {esc(tt(57))}</li><li><b>2</b> {esc(tt(58))}</li></ul>
<div class="ah">{esc(t(59).strip())}</div><div class="cities">{img("city/pisa.webp")}<span>{esc(tt(61))}</span>{img("city/ita_4_back.webp")}<span>{esc(tt(62))}</span></div>
<p class="sm">{esc(t(60))}</p></div></div>''')

# ---------- How to play ----------
h1(t(63))
p(esc(t(64)) + ' ' + img('tok/vp2.webp', 'ico') + esc(t(65)) + esc(t(66)), raw=True)
h2(t(67))
p('<b>' + esc(t(68)) + '</b>' + esc(t(69) + t(70) + t(71)) + ico('infl') + esc(t(72)) + '<b>' + esc(t(73)) + '</b>' + esc(t(74)) + '<b>' + esc(t(75)) + '</b>', raw=True)
add(ex(t(78), img('cards/31.webp', 'excard')))

h2(t(79))
p(esc(t(80)) + '<b>' + esc(t(81)) + '</b>' + esc(t(82)), raw=True)
add(f'<h3>{esc(t(83).strip())}</h3>')
types = ''.join(ico('t_' + k) + esc(t(n)) for k, n in zip('AMNR', (87, 88, 89, 90)))
p(esc(t(84)) + '<b>' + esc(t(85)) + '</b>' + esc(t(86)) + types + esc(t(91)), raw=True)
add(ex(t(93), img('cards/24.webp', 'excard') + img('city/pisa.webp', 'excity')))
add(f'<h3>{esc(t(94).strip())}</h3>')
p(esc(t(95)) + ico('coin') + esc(t(96)) + ico('infl') + esc(t(97)), raw=True)
add(f'''<div class="costs"><div class="cr"><div class="ck">{ico("stu","ci")}<span>→</span>{ico("prof","ci")}</div><div><b>{esc(t(98).replace('=>','→'))}</b>{esc(t(99))}</div></div></div>''')
add(f'''<div class="costs"><div class="cr"><div class="ck">{ico("prof","ci")}<span>→</span>{ico("emer","ci")}</div><div><b>{esc(t(100).replace('=>','→'))}</b>{esc(t(101))}{TYPES}{esc(t(102))}</div></div></div>''')
add(f'''<div class="costs"><div class="cr"><div class="ck">{ico("prof","ci")}<span>→</span>{ico("rect","ci")}</div><div><b>{esc(t(103).replace('=>','→'))}</b>{esc(t(104))}{esc(t(105))}{TYPES}{esc(t(106))}
<div class="imp"><b>{esc(t(107))}</b>{esc(t(108))}{esc(t(109))}</div></div></div></div>''')
add(ex(t(111), img('cards/45.webp', 'excard') + img('obj/A1.webp', 'exobj') + img('tok/vp2.webp', 'extok')))

h2(t(112))
p(t(113))
add(ex(t(115)))

h2(t(116).strip())
p(t(117) + t(118))
add(f'<ul class="two"><li>{ico("cross")}<span>{esc(t(119))}</span></li><li>{ico("check")}<span>{esc(t(120))}</span></li></ul>')
p('<b>' + esc(t(121)) + '</b>' + esc(t(122)) + '<i>' + esc(t(123)) + '</i>' + esc(t(124)), raw=True)
add(ex(t(126), img('book/9.webp', 'excard') + img('book/14.webp', 'excard') + img('book/20.webp', 'excard') + img('book/6.webp', 'excard')))

h2(t(127))
p(esc(t(128)) + esc(t(129)) + esc(t(130)), raw=True)
p(esc(t(131)) + '<b>' + esc(t(132)) + '</b>' + esc(t(133)), raw=True)
add(ex(t(135) + L['opp'] + t(137) + t(138) + L['opp'] + t(139), img('tok/vp2.webp', 'extok') + ico('rect', 'extok')))

# ---------- Appendix ----------
brk()
h1(t(140))
h2(t(141))
cells = ''.join(f'<div class="bk">{img(f"book/{n}.webp")}<span>{esc(I18N["B_"+str(n)])}</span></div>' for n in range(1, 25))
add(f'<div class="bookgrid">{cells}</div>')
h2(t(155))
cells = ''.join(f'<div class="ob">{img(f"obj/{k}.webp")}<span>{esc(I18N["O_"+k])}</span></div>' for k in ['A1', 'A2', 'B1', 'B2', 'C1', 'C2', 'D1', 'D2'])
add(f'<div class="objgrid">{cells}</div>')
h2(t(161))
cells = ''.join(f'<div class="rc">{img(f"rect/{k}.webp")}<span><b>{L["vp"]}</b> · {esc(I18N["R_"+k])}</span></div>' for k in ['1a', '1b', '2a', '2b', '3a', '3b', '4a', '4b', '5a', '5b'] if k not in NO_RECT)
add(f'<div class="rgrid">{cells}</div>')

def city(slug, name, eff, extra=''):
    eff = eff.strip()
    eff = re.sub(r'^[-–]\s*', '', eff)
    return f'<div class="cy">{img(f"city/{slug}.webp")}<div><b>{esc(name.strip())}</b> {extra}{eff}</div></div>'
def lvl(n): return ico(f'lv_{n}')
J = [
 ('ger', t(175), None, [city('heidelberg', t(176), esc(t(177)) + lvl(1) + esc(t(178))),
                        city('vienna', t(179), esc(t(180)) + lvl(2) + esc(t(181))),
                        city('praha', t(182), esc(t(183)) + lvl(3) + esc(t(181)))]),
 ('eng', t(184), None, [city('cambridge', t(185), esc(t(186))), city('oxford', t(187), esc(t(188)))]),
 ('fra', t(189), None, [city('toulouse', t(190), esc(t(191))), city('avignon', t(192), esc(t(193))), city('paris', t(194), esc(t(195)))]),
 ('ita', t(196), t(197), [city('pisa', t(198), esc(t(199))), city('padova', t(200), esc(t(201))), city('bologna', t(202), esc(t(203)))]),
 ('por', t(204), None, [city('coimbra', t(207), esc(t(208))), city('lisboa', t(205), esc(t(206)))]),
 ('spa', t(209), None, [city('valladolid', t(210), esc(t(211))), city('salamanca', t(212), esc(t(213))), city('barcelona', t(214), esc(t(215)))]),
]
JG = [
 ('byz', t(217), t(218), [city('thessaloniki', t(219), esc(t(220)) + '<b>' + esc(t(221)) + '</b>' + esc(t(222))),
                          city('constantinople', t(223), esc(t(224)))]),
 ('mor', t(225), None, [city('sale', t(226), esc(t(227))), city('meknes', t(228), esc(L['meknes'])), city('fes', t(231), esc(t(232)))]),
 ('slk', t(233), None, [city('samarkand', t(234), esc(t(235))), city('kashgar', t(236), esc(t(237))), city('beijing', t(238), esc(t(239)))]),
]
def journey(c, name, note, cities):
    nt = f'<div class="note">{esc(note)}</div>' if note else ''
    if c == 'byz':
        nt = f'<div class="note">{esc(note)} ' + ''.join(img(f'tok/const_{k}.webp', 'ico') for k in ['artist', 'merchant', 'noble', 'religious']) + '</div>'
    return f'<div class="jr"><div class="jh">{img(f"tok/country_{c}.webp","flag")}<span>{esc(name.strip())}</span></div>{nt}<div class="jc">{"".join(cities)}</div></div>'
h2(t(174))
ALL = {j[0]: j for j in J + JG}
for c in ['byz', 'ger', 'eng', 'fra', 'ita', 'mor', 'por', 'slk', 'spa']: add(journey(*ALL[c]))

brk()
h2(t(240))
def row(title, pairs):
    return f'<div class="icr"><div class="ich">{esc(title)}</div><div class="icl">' + ''.join(f'<span class="ici">{a}<span>{esc(b.strip())}</span></span>' for a, b in pairs) + '</div></div>'
add(row(t(241), [(ico('t_A'), t(242)), (ico('t_M'), t(243)), (ico('t_N'), t(244)), (ico('t_R'), t(245)), (ico('t_any'), t(246))]))
add(row(t(247), [(lvl(1), t(248)), (lvl(2), t(249)), (lvl(3), t(250))]))
add(row(t(251), [(ico('stu'), t(252)), (ico('prof'), t(253)), (ico('emer'), t(254)), (ico('rect'), t(255))]))
add(row(t(256), [(ico('coin'), t(257)), (ico('infl'), t(258))]))
add(f'<div class="icw">{ic2("choice")}<span>{esc(t(259).strip())}</span></div>')
add(f'<div class="icw">{ico("trav")}<span>{esc(t(260).strip())}</span></div>')
add(f'<div class="icw"><span class="icg">{ico("trav_a")}{ico("trav_b")}{ico("trav_c")}</span><span>{esc(IC["trav"])}</span></div>')
add(f'<div class="icw">{ic2("per","ico big")}<span>{esc(IC["per"])}</span></div>')
add(f'<div class="icr"><div class="ich">{esc(IC["h_low"])}</div></div>')
add(f'<div class="icw"><span class="icg">{"".join(ic2("cap_"+k) for k in "AMNR")}</span><span>{esc(IC["cap"])}</span></div>')
add(f'<div class="icw">{ic2("cap_any")}<span>{esc(IC["cap_any"])}</span></div>')
add(f'<div class="icw">{ico("promo")}<span>{esc(IC["promo_low"])}</span></div>')
add(f'<div class="icw">{ic2("ribbons","ico wide")}<span>{esc(IC["ribbons"])}</span></div>')
h3o = t(261)
add(f'<div class="icr"><div class="ich">{esc(h3o)}</div></div>')
for a, b in [(ico('promo'), t(262)), (ico('reorg'), t(263)), (ico('book'), t(264)), (ico('letter'), t(265)),
             (ic2('hire2', 'ico big'), IC['hire']), (ic2('pfree', 'ico big'), IC['pfree']), (ic2('elim', 'ico big'), IC['elim'])]:
    add(f'<div class="icw">{a}<span>{esc(b.strip())}</span></div>')
add(row(t(266), [(ico('w_ARC'), t(267)), (ico('w_MUS'), t(268)), (ico('w_PAI'), t(269)), (ico('w_SCU'), t(270)), (ico('w_THE'), t(271))]))
h2(t(272))
SP = [t(273), t(274), t(275), t(276), t(277), t(278) + t(279) + t(280), t(281), t(282), t(283) + t(284) + t(285), t(286)]
cells = ''.join(f'<div class="spc"><img src="sp/sp{k}.png"><span>{esc(s.strip())}</span></div>' for k, s in enumerate(SP, 1))
add(f'<div class="spgrid">{cells}</div>')

# ---------- page shell ----------
css = open('/home/claude/rulebook/style.css').read()
row2 = ''.join(f'<span>{esc(x.strip())}</span>' for x in t(2).split(' - '))
html = f'''<!DOCTYPE html><html lang="{LANG}"><head><meta charset="utf-8"><title>Magister – {L["rb"]}</title>
<style>{css}</style></head><body>
<section class="page cover"><img class="full" src="{M}tok/cover.webp" alt="">
<div class="band"><div class="rb">{esc(L["rb"])}</div><div class="row">{row2}</div></div></section>
<div id="src">{"".join(B)}</div>
<script>
window.addEventListener('load',()=>{{
const src=document.getElementById('src');let n=1,page,inner;
function newPage(){{n++;page=document.createElement('section');page.className='page parch';inner=document.createElement('div');inner.className='inner';page.appendChild(inner);
const f=document.createElement('div');f.className='folio';f.innerHTML='<b>'+n+'</b>';page.appendChild(f);document.body.insertBefore(page,src);}}
const over=()=>inner.scrollHeight>inner.clientHeight+1;
newPage();
for(const b of [...src.childNodes]){{
  if(b.nodeType!==1) continue;
  if(b.classList.contains('brk')){{ if(inner.children.length) newPage(); continue; }}
  inner.appendChild(b);
  if(over() && inner.children.length>1){{
    inner.removeChild(b);
    const carry=[];
    while(inner.lastElementChild && /^H[123] |orn/.test(inner.lastElementChild.tagName+' '+inner.lastElementChild.className) && inner.children.length>1){{carry.unshift(inner.lastElementChild);inner.removeChild(inner.lastElementChild);}}
    newPage(); carry.forEach(c=>inner.appendChild(c)); inner.appendChild(b);
  }}
}}
src.remove();document.body.dataset.ready=1;
}});
</script></body></html>'''
open(f'/home/claude/rulebook/rules_{LANG}.html', 'w').write(html)
print('ok', LANG, len(B), 'blocks')
