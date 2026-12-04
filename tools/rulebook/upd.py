# Rulebook update of 30/11/2026 (author's new EN version, corrected where it contradicted the app).
# Applied on top of runs_en.json / fr_tr.F / tr.T by build.py.
import re

L4 = ('en', 'fr', 'it', 'es')

# Full replacements of runs: idx -> (en, fr, it, es)
FULL = {
 13: ("24 City tiles (from 9 journeys)", "24 tuiles Ville (de 9 voyages)", "24 tessere Città (di 9 viaggi)", "24 losetas de Ciudad (de 9 rutas)"),
 16: ("12 Emeritus VP tokens (", "12 jetons PV Émérite (", "12 segnalini PV Emerito (", "12 fichas de PV de Emérito ("),
 25: ("Shuffle the 9 Journey tiles face down and draw 3 of them (return the remaining ones to the box): place them face up next to the main board, each one next to the last space of a journey track. Then, take all the City tiles that correspond to these journeys and place each of them on the numbered space that corresponds to the number indicated on the tile. Flip all City tiles to their front side.",
      "Mélangez les 9 tuiles Voyage face cachée et piochez-en 3 (remettez les autres dans la boîte) : placez-les face visible à côté du plateau principal, chacune à côté de la dernière case d’une piste de voyage. Prenez ensuite toutes les tuiles Ville de ces voyages et placez chacune d’elles sur l’emplacement numéroté correspondant au numéro indiqué sur la tuile. Retournez toutes les tuiles Ville sur leur face visible.",
      "Mescola le 9 tessere Viaggio a faccia in giù e pescane 3 (rimetti le altre nella scatola): mettile a faccia in su accanto alla plancia principale, ciascuna accanto all’ultima casella di un percorso di viaggio. Poi prendi tutte le tessere Città di questi viaggi e metti ciascuna sulla casella numerata che corrisponde al numero indicato sulla tessera. Gira tutte le tessere Città sul lato frontale.",
      "Baraja las 9 losetas de Ruta boca abajo y roba 3 (devuelve las demás a la caja): colócalas boca arriba junto al tablero principal, cada una junto a la última casilla de un recorrido de viaje. Después, toma todas las losetas de Ciudad de esas rutas y coloca cada una en la casilla numerada que corresponde al número indicado en la loseta. Da la vuelta a todas las losetas de Ciudad por su cara frontal."),
 31: (" and place them next to the main board to form the Character deck. Then, take 6/9/12 Level 2 cards ", None, None, None),
 91: ("). Each player starts the game with an ability of each type printed on their player board, plus the Professor they selected at setup.", None, None, None),
 232: (" - Hire any Character from the row (pay its Influence cost, if any), resolve its Hiring bonus, then choose Activation or Promotion as usual.",
       " - Recrutez n’importe quel Personnage de la rangée (en payant son coût en Influence, s’il y en a un), résolvez son bonus de recrutement, puis choisissez Activation ou Promotion, comme d’habitude.",
       " - Assumi un qualsiasi Personaggio dalla riga (pagandone l’eventuale costo in Influenza), risolvi il suo bonus di assunzione, poi scegli Attivazione o Promozione, come al solito.",
       " - Recluta cualquier Personaje de la fila (pagando su coste de Influencia, si lo hay), resuelve su bonus de reclutamiento y después elige Activación o Promoción, como de costumbre."),
 224: (" - Choose a Constantinople token: demote one of your Emeritus of the type indicated on the token, flip the token (it is now worth 1 VP) and gain it.",
       None,
       " - Scegli un segnalino Costantinopoli: retrocedi uno dei tuoi Emeriti del tipo indicato sul segnalino, gira il segnalino (ora vale 1 PV) e prendilo.",
       " - Elige una ficha de Constantinopla: degrada a uno de tus Eméritos del tipo indicado en la ficha, dale la vuelta a la ficha (ahora vale 1 PV) y tómala."),
}

# Substitutions inside existing runs: idx -> {lang: [(old, new), ...]}
SUB = {
 4: {'en': [("Recruit promising students,", "Recruit promising characters as students,")],
     'fr': [("Recrutez des étudiants prometteurs,", "Recrutez des personnages prometteurs comme étudiants,")],
     'it': [("Recluta studenti promettenti,", "Recluta personaggi promettenti come studenti,")],
     'es': [("Recluta estudiantes prometedores,", "Recluta personajes prometedores como estudiantes,")]},
 32: {'en': [("at the bottom of the player board", "at the bottom of the main board")],
      'it': [("nella parte inferiore della plancia.", "nella parte inferiore della plancia principale.")],
      'es': [("de la parte inferior del tablero.", "de la parte inferior del tablero principal.")]},
 26: {'en': [("a number of 1 VP tokens ", "a number of Bologna tokens ")],
      'it': [("segnalini da 1 PV ", "segnalini Bologna ")],
      'es': [("fichas de 1 PV ", "fichas de Bolonia ")]},
 55: {'en': [("(perchmint)", "(parchment)")]},
 102: {'en': [("if you meet its condition.", "if you meet its condition and if at least one Emeritus VP token is left."), ("the condition of the Emeritus", "the condition of the objective")],
       'fr': [("si vous remplissez sa condition.", "si vous remplissez sa condition et s’il reste au moins un jeton PV Émérite.")],
       'it': [("se ne soddisfi la condizione.", "se ne soddisfi la condizione e se resta almeno un segnalino PV Emerito."), ("la condizione dell'Emerito", "la condizione dell'obiettivo")],
       'es': [("si cumples su condición.", "si cumples su condición y queda al menos una ficha de PV de Emérito."), ("la condición del Emérito", "la condición del objetivo")]},
}

# "Student" card / deck / row becomes "Character" (Student stays the status)
RENAME_IDX = [206, 8, 9, 10, 31, 32, 44, 51, 54, 67, 69, 70, 71, 72, 86, 99, 112, 113, 115, 117, 118, 129]
RENAME = {
 'en': [("Starting Students", "Starting Characters"), ("Student cards", "Character cards"), ("Student card", "Character card"),
        ("Student deck", "Character deck"), ("Students row", "Characters row"), ("Student row", "Characters row"),
        ("Hire a Student", "Hire a Character"), ("a new Student", "a new Character"), ("the Students that were", "the Characters that were"),
        ("Student type", "Character type"), ("hiring Students", "hiring a Character")],
 'fr': [("cartes de départ", "Personnages de départ"), ("cartes Étudiant", "cartes Personnage"), ("carte Étudiant", "carte Personnage"),
        ("pioche Étudiants", "pioche Personnages"), ("rangée d’Étudiants", "rangée de Personnages"), ("Recruter un Étudiant", "Recruter un Personnage"),
        ("un nouvel Étudiant", "un nouveau Personnage"), ("les Étudiants qui étaient", "les Personnages qui étaient"), ("Type de l’Étudiant", "Type du Personnage"),
        ("recrutement d’Étudiants", "recrutement de Personnages")],
 'it': [("Studenti iniziali", "Personaggi iniziali"), ("carte Studente", "carte Personaggio"), ("carta Studente", "carta Personaggio"),
        ("mazzo Studenti", "mazzo Personaggi"), ("riga degli Studenti", "riga dei Personaggi"), ("Assumi uno Studente", "Assumi un Personaggio"),
        ("un nuovo Studente", "un nuovo Personaggio"), ("gli Studenti che erano", "i Personaggi che erano"), ("Tipo di Studente", "Tipo di Personaggio"),
        ("assumi Studenti", "assumi Personaggi")],
 'es': [("Estudiantes iniciales", "Personajes iniciales"), ("cartas de Estudiante", "cartas de Personaje"), ("carta de Estudiante", "carta de Personaje"),
        ("mazo de Estudiantes", "mazo de Personajes"), ("fila de Estudiantes", "fila de Personajes"), ("Recluta un Estudiante", "Recluta un Personaje"),
        ("un nuevo Estudiante", "un nuevo Personaje"), ("los Estudiantes que estaban", "los Personajes que estaban"), ("Tipo de Estudiante", "Tipo de Personaje"),
        ("reclutar Estudiantes", "reclutar Personajes")],
}

# New strings
NEW = {
 'jt': ("9 Journey tiles", "9 tuiles Voyage", "9 tessere Viaggio", "9 losetas de Ruta"),
 'ct': ("4 Constantinople tokens of value 1 VP", "4 jetons Constantinople de valeur 1 PV", "4 segnalini Costantinopoli da 1 PV", "4 fichas de Constantinopla de 1 PV"),
 'byz1': ("If the Byzantine Empire journey is in play, place a number of Constantinople tokens ", "Si le voyage de l’Empire byzantin est en jeu, placez à l’extrémité de sa piste un nombre de jetons Constantinople ",
          "Se il viaggio dell’Impero bizantino è in gioco, metti alla fine del percorso un numero di segnalini Costantinopoli ", "Si la ruta del Imperio bizantino está en juego, coloca al final del recorrido un número de fichas de Constantinopla "),
 'byz2': (" equal to the number of players at the end of the track.", " égal au nombre de joueurs.", " pari al numero di giocatori.", " igual al número de jugadores."),
 'tip': ("Tip: for your first game, we recommend Central Europe, Italy and Spain.", "Conseil : pour votre première partie, nous vous recommandons l’Europe centrale, l’Italie et l’Espagne.",
         "Consiglio: per la prima partita ti consigliamo Europa centrale, Italia e Spagna.", "Consejo: para tu primera partida, te recomendamos Europa central, Italia y España."),
 's7': ("Take the Emeritus VP tokens ", "Prenez les jetons PV Émérite ", "Prendi i segnalini PV Emerito ", "Toma las fichas de PV de Emérito "),
 's7b': (" and place them above each Emeritus Objective tile, VP side face up, according to the number of players:",
         " et placez-les au-dessus de chaque tuile Objectif Émérite, face PV visible, selon le nombre de joueurs :",
         " e mettili sopra ogni tessera Obiettivo Emerito, con il lato PV a faccia in su, in base al numero di giocatori:",
         " y colócalas encima de cada loseta de Objetivo de Emérito, con la cara de PV boca arriba, según el número de jugadores:"),
 's7_2': ("2 players: one 2 VP token.", "2 joueurs : un jeton 2 PV.", "2 giocatori: un segnalino da 2 PV.", "2 jugadores: una ficha de 2 PV."),
 's7_3': ("3 players: one 2 VP token on top of one 1 VP token.", "3 joueurs : un jeton 2 PV au-dessus d’un jeton 1 PV.", "3 giocatori: un segnalino da 2 PV sopra un segnalino da 1 PV.", "3 jugadores: una ficha de 2 PV encima de una ficha de 1 PV."),
 's7_4': ("4 players: two 2 VP tokens.", "4 joueurs : deux jetons 2 PV.", "4 giocatori: due segnalini da 2 PV.", "4 jugadores: dos fichas de 2 PV."),
}

# 30/11 soir : à 4 joueurs, 3 jetons par objectif (2/1/1) -> 4 jetons de 2 PV et 8 de 1 PV
SUB.setdefault(17,{}); SUB.setdefault(18,{})
for L in ('en','fr','it','es'):
    SUB[17].setdefault(L,[]).append((' 8 ',' 4 ')); SUB[18].setdefault(L,[]).append((' 4 ',' 8 '))
SUB[102]['en'].append(("the next token is worth 1 VP in 3-player games and 2 VP in 4-player games;","the following tokens are worth 1 VP;"))
SUB[102]['fr']=SUB[102].get('fr',[])+[("le jeton suivant vaut 1 PV à 3 joueurs et 2 PV à 4 joueurs ;","les jetons suivants valent 1 PV ;")]
SUB[102]['it'].append(("il segnalino successivo vale 1 PV a 3 giocatori e 2 PV a 4 giocatori;","i segnalini successivi valgono 1 PV;"))
SUB[102]['es'].append(("la ficha siguiente vale 1 PV con 3 jugadores y 2 PV con 4 jugadores;","las fichas siguientes valen 1 PV;"))
NEW['s7_4']=("4 players: one 2 VP token on top of two 1 VP tokens.","4 joueurs : un jeton 2 PV au-dessus de deux jetons 1 PV.","4 giocatori: un segnalino da 2 PV sopra due segnalini da 1 PV.","4 jugadores: una ficha de 2 PV encima de dos fichas de 1 PV.")

def apply(i, lang, s):
    k = L4.index(lang)
    if i in FULL and FULL[i][k] is not None:
        s = FULL[i][k]
    for old, new in SUB.get(i, {}).get(lang, []):
        assert old in s, (i, lang, old)
        s = s.replace(old, new)
    if i in RENAME_IDX:
        for old, new in RENAME[lang]:
            s = s.replace(old, new)
    return s

def new(key, lang):
    return NEW[key][L4.index(lang)]

# 04/12/2026 : effets particuliers alignés sur la nouvelle iconographie des cartes
FULL[281] = (" Hire any one of the first 4 Characters of the row without spending Influence. Apply its top and bottom banners as usual.",
             " Recrutez l’un des 4 premiers Personnages de la rangée sans dépenser d’Influence. Appliquez ses bannières supérieure et inférieure comme d’habitude.",
             " Assumi uno qualsiasi dei primi 4 Personaggi della riga, senza spendere Influenza. Applica come al solito i suoi nastri superiore e inferiore.",
             " Recluta a cualquiera de los 4 primeros Personajes de la fila sin gastar Influencia. Aplica como de costumbre sus bandas superior e inferior.")
FULL[286] = (" Move each of your Travelers 2 spaces, on the journey shown by its landscape (sea, plain or mountain, as at the start of each track).",
             " Déplacez chacun de vos Voyageurs de 2 cases, sur le parcours indiqué par son paysage (mer, plaine ou montagne, comme au départ de chaque piste).",
             " Muovi ciascuno dei tuoi Viaggiatori di 2 caselle, sul percorso indicato dal suo paesaggio (mare, pianura o montagna, come all’inizio di ogni percorso).",
             " Mueve cada uno de tus Viajeros 2 casillas, en el recorrido que indica su paisaje (mar, llanura o montaña, como al inicio de cada recorrido).")
