# Magister — fiche de reprise

À lire au début de toute nouvelle conversation sur l'app Magister.

## Le projet

- **Magister** : jeu de société de Flaminia Brasini, Virginio Gigli et Marco Pranzo (illustrations Miguel Coimbra), édité par **Mosaic Studio**. 2 à 4 joueurs.
- Cette app web est le prototype numérique. Elle permet de jouer contre l'IA, en local (même écran) ou en ligne, avec un tutoriel, une visite guidée, des statistiques et un onglet d'entraînement de l'IA. Elle existe en français, anglais, italien et espagnol.
- Le propriétaire est **StFrantic82** (designer, Mosaic Studio). Il écrit en français et transmet aux auteurs des PDF en anglais, parfois en français et en italien.

## Où vit le code

- **Dépôt GitHub** : `StFrantic82/Magister`, publié par GitHub Pages. C'est la référence.
- **Copie sur claude.ai** : artefact « Magister », slug `0fec79db-37e1-4afd-800f-cc6a66acd4a6` (https://claude.ai/artifact/2y3jhTXTNzQRLy2uHBgayT), créé le 29/11/2026 pour remplacer l’ancien (slug 183b8b57-…, à supprimer). On le republie avec `publish_files` en donnant la dernière version comme `base_version`. Une session sans accès réseau ne peut modifier que les artefacts qu’elle a créés : dans ce cas, republier depuis une conversation ouverte sur la page de l’artefact.
- **Commits** : signés `StFrantic82` / `StFrantic82@users.noreply.github.com`.
- **Cache** : chaque modification augmente le paramètre `?v=NOMBRE` des scripts dans `index.html` et `ui.js` (sim-worker inclus). Sans ça, le navigateur garde l'ancienne version. L'utilisateur fait ensuite Cmd+Shift+R.

### Fichiers

| Fichier | Rôle |
|---|---|
| `engine.js` | Règles et IA. État JSON pur, pile de tâches, `ask()` pour les décisions. |
| `ui.js` | Toute l'interface, les statistiques, la visite guidée et l'onglet IA. |
| `data.js` | Cartes (80), Livres, Recteurs, objectifs, pays et villes. |
| `i18n.js`, `i18n2.js` | Textes dans les 4 langues (`fr`, `en`, `it`, `es`). |
| `sim-worker.js` | Simulations et entraînement en arrière-plan. |
| `net-firebase.js`, `firebase-config.js` | Jeu en ligne et statistiques partagées (Firestore). |
| `cards/`, `rect/`, `obj/`, `city/`, `tok/`, `ic/`, `let/`, `book/` | Images. |
| `tools/` | Scripts de simulation et de test pour Node (voir plus bas). |

## Règles en place dans l'app

À l'accueil, on choisit la règle de la partie. Elle est enregistrée dans la partie (`s.rules`, `s.ruleSet`).

- **Classique** : fin à 8 PV, jetons Émérites 3 / 2 / 2…, Recteur à 8 d'influence, Émérite à 6 pièces.
- **Règle des 6** (proposée aux auteurs) : fin à 6 PV, Recteur à 6 d'influence, Émérite à 6 pièces. Jetons Émérites selon le nombre de joueurs : **2 joueurs : un jeton de 2 PV · 3 joueurs : 2 / 1 · 4 joueurs : 2 / 2**.

Dans le code, `RULESETS` et `rulesOf(s)` sont dans `engine.js`, et `curRules()` et `SIXTXT` (textes adaptés à la règle) dans `ui.js`. `setVariant()` ne sert qu'aux simulations.

### Choix de règles déjà validés

- Les Livres se jouent ou se défaussent uniquement en cliquant dessus.
- La défausse de Salé est obligatoire. Une Promotion choisie doit être faite.
- Le premier joueur est tiré au sort.
- Recteurs 5a et 5b : nouvelles tuiles depuis le 30/11/2026 (les anciennes, à effet immédiat, sont abandonnées), toutes deux liées à l'Activation, sans exception de règle. **5a Fondateur** : la capacité imprimée sur le plateau s'active 2 fois. **5b Chaire d'honneur** : le Recteur s'active à chaque Activation, quel que soit le type demandé (après le plateau, avant les Professeurs). Une version « le Recteur compte comme un Émérite » a été essayée puis écartée (trop d'exceptions, et la plus forte des tuiles : 78 % de prise, indice 1,26). Tests : `tools/rect5test.js`. `NO_RECT` (engine.js) permet de retirer des tuiles.
- Martin (carte 39) active **Religieux**. Son image a été retouchée en attendant l'illustrateur, et l'original est conservé hors du dépôt. On a ainsi 11 cartes par type activé, plus 15 Jokers et 5 cartes sans activation.

## IA

- **Niveaux** : Flaminia (Difficile), Virginio (Moyen), Marco (Facile), avec les couleurs or, argent et bronze.
- **Évaluation** : régression linéaire (`evalFeat`, poids dans `DEFAULT_W`, `W_VERSION=5`) qui prédit le nombre de tours restants avant le seuil de victoire : l'IA cherche toujours à finir le plus vite possible (rush). Poids réappris le 30/11/2026 sur 2 000 parties de la règle des 6 (`gen.js` avec `VARIANT` 6 PV, `INTER=1 fit.py :5`, copie dans `tools/weights_rule6_2026-11-30.json`). Contre les anciens poids : 54 % à 2 joueurs (600 parties), 38,5 % à 3 (200), 25,8 % à 4 (120), et parties IA contre IA plus courtes de 0,3 manche à 2 joueurs (10,5 contre 10,8). Écarts entre niveaux inchangés : Difficile bat Moyen 77,5 %, Facile 92 %.
- **Difficile** joue en MCTS dans les parties jouées (400 itérations, recherche limitée à son propre tour). Moyen et Facile utilisent l'heuristique avec du bruit.
- **Information cachée** (`hiddenClone`) : l'IA ne voit pas les Livres adverses. Les niveaux 2 et 3 sont respectés, et les cartes de Lisboa restent connues de leur seul poseur.
- **Durées en partie IA contre IA** (règle classique, 2 joueurs) : environ 10,8 manches en Difficile, 12,4 en Moyen, 13,7 en Facile.

## Analyses déjà faites (règle des 6)

Elles sont détaillées dans `tools/pdf_rule6_answers.py`, qui génère le PDF envoyé aux auteurs.

- Les objectifs passent d'environ 70 % des PV du vainqueur à environ 52 %. Un vainqueur sur trois gagne avec un seul objectif.
- La durée ne change pas à 2 et 3 joueurs. À 4 joueurs, la partie dure environ une demi-manche de moins (9,9 manches contre 10,4).
- Le hasard n'augmente pas de façon mesurable : Difficile bat Moyen dans 77 % des parties (76 % en classique), et bat Facile dans 90 % (89 %).
- Avec le Recteur à 6, il est pris beaucoup plus souvent (68 à 89 % des joueurs), sans tuile dominante.
- Un Émérite à 8 pièces ne rééquilibre pas : il rallonge la partie.

## Scripts (`tools/`)

On les lance avec Node depuis `tools/`. Ils chargent `../data.js` et `../engine.js`.

| Script | Usage |
|---|---|
| `duel.js A B N [joueurs] [graine]` | Duel entre deux configurations d'IA, par exemple `'{}' '{}' 200`. |
| `var6.js '{variante}' N joueurs [graine]` | Répartition des PV, Recteurs et durée pour une variante de règle. |
| `var7.js '{variante}' N niveauA niveauB [graine]` | Émérites, Livres, activation verte et écart de niveau. |
| `gen.js N graine sortie.json` + `fit.py` | Génère des parties puis réapprend les poids de l'IA. |
| `lvl.js`, `rectest.js`, `slktest.js`, `eltest.js`, `bkpromo.js`, `hctest.js` | Tests de non-régression. |

Exemple de variante : `{"goal":6,"rcost":6,"tokBy":{"2":[2],"3":[2,1],"4":[2,1,1]},"noRect":[]}`.

## Façon de travailler attendue

- Répondre en français.
- Après chaque modification : tester (Node et/ou Playwright), pousser sur GitHub, republier l'artefact claude.ai, puis faire un résumé court.
- Ne jamais lancer de simulation d'analyse avec les Recteurs 5a et 5b.

## Pistes ouvertes

- Retours des auteurs sur la règle des 6 et sur les jetons selon le nombre de joueurs.
- Corriger l'illustration de Martin (icône Religieux) chez l'illustrateur.
- Le salon d'une partie en ligne n'affiche pas la règle choisie aux invités.
- Jetons Émérite (règle des 6) : 1 jeton de 2 PV à 2 joueurs ; 2 PV puis 1 PV à 3 joueurs ; 2 PV, 1 PV, 1 PV à 4 joueurs (depuis le 30/11/2026, avant 2/2). Matériel : 4 jetons de 2 PV et 8 de 1 PV.
- Zone université : visuel du plateau personnel (tok/playerboard.webp) avec la tuile Recteur dans le cadre en haut à gauche (la carte Recteur à gauche du plateau, qui se décale alors vers la droite), les jetons Émérite dans les 4 cases de type, et les rangées Émérites / Professeurs / Étudiants alignées sur les chapeaux (CSS .pbwrap).

## Version 2 (01/12/2026) — RETIRÉE le 02/12/2026 : seule la Version 1 (« six ») est jouable, plus de choix à l'accueil ni de filtre « règle » dans les stats (les stats ne montrent que les parties « six »). Ce qui suit est l'historique.
- Choix « Version 1 / Version 2 » sur l'accueil (local, en ligne, simulations). RULESETS.v2 = règle des 6 avec pcost 4, ecost 8, rcost 8.
- PCOST/ECOST sont désormais recopiés depuis s.rules dans syncRules (pcost/ecost), plus seulement par setVariant.
- Textes : ruleTxt applique V2TXT (3→4, 6→8 pièces, 6→8 influence) quand pcost=4. Barre de partie : « · Version 2 ». Stats filtrables par v2.
- IA : mêmes poids que la Version 1 (pas réentraînée pour v2). Test : tools/v2test.js.
- Stats (01/12/2026) : MAXG=3000 parties gardées (les plus récentes). Stockage local en IndexedDB (base « magister », magasin « kv », clé mag_stats), reprise automatique de l'ancien localStorage. Lecture de la base partagée triée par t décroissant quand c'est possible.
- Voyages (02/12/2026) : le panneau Voyages affiche la carte du plateau (tok/journeymap.webp, recadrée de l'image HD du plateau) au lieu de 3×13 cases. Positions mesurées sur le plateau (repère 950×370) : case 0 x=690, cases n≥1 x=741,2+73,1·(n−1), y = 98,5 / 219,5 / 327,6 (origine du recadrage 650,30). Tuiles Ville posées sur leur case (.jcity, garde les classes cell city pour l'aperçu au survol), voyageurs (.jtravs) au-dessus de la case, case cible cliquable .jdot.target. Tester en http (le masque des chevaux ne charge pas en file://).
- Print and play (02/12/2026) : rules/Magister_PrintAndPlay.pdf (A4, 31 pages ; Personnages 54×80 mm, 8 par page A4 paysage groupés par niveau (2+2+6 pages) + 3 pages de dos ; Livres 41×63 mm ; 1 page de 2 plateaux joueur de 258 mm de haut ; recto-verso bord long), lien « ✂ Print and Play » dans la barre de l'accueil. Générateur : tools/pnp/build.py (reportlab) ; match.py/match.json retrouvent pour chaque visuel de l'app le fichier HD envoyé par l'auteur (uploads) ; gen/ = éléments fabriqués (dos de Villes Route de la soie, verso 1 PV des jetons Bologne/Constantinople, voyageurs aux couleurs des joueurs). Plateau joueur HD corrigé (Livre sur le ruban Artiste) dans /home/claude/pnp/playerboard_hd.jpg. Plateau principal en 4 A4 (540 mm de large).
- Nouveaux visuels des cartes 17 à 80 (08/12/2026) : cards/*.webp en 300×444, cache images cartes ?v=11 ; effets inchangés (vérifiés carte par carte). Icônes d'effets particuliers de la règle (tools/rulebook/sp) recadrées depuis les nouveaux visuels avec /home/claude/pnp/vy.json ; règle et PnP régénérés.
- Paquets de Personnages renommés niveau 0/1/2 (ex-1/2/3) le 09/12/2026 : règle (DECK_LV dans tools/rulebook/build.py, textes 8,9,10,30,31,43) et PnP. En interne, CARD.lvl (0 départ, 1 Bronze, 2 Argent, 3 Or) et back1-3.webp inchangés ; les dos affichent encore 1/2/3.
- Iconographie de la règle (09/12/2026) : nouvelles icônes recadrées des cartes (tools/rulebook/mkic2.py → tools/rulebook/ic2 : jeton pièces/influence, toques d'activation, « pour chaque », recrutement gratuit, promotion gratuite, défausse d'Étudiant, rubans) + voyages par parcours ; textes 4 langues dans ICT (build.py).
- Bouton « Annuler le coup » (15/12/2026, partie locale uniquement) dans la barre du haut : turnHist garde l'état au début de chacun de mes coups (snapTurn dans act et bookAct, clé setup ou main + turnNo + joueur) ; undoTurn revient au début de mon dernier coup en effaçant aussi les coups de l'IA. Le petit bouton « Annuler » (dernière décision, hist) reste.
- Règle Google Docs EN (doc 1WWgv3_y3LavyPGQNU_hm9VxUzsqA0opoFKacIgCZLJc) mise à jour le 16/12/2026 : niveaux 0/1/2, bannière en haut à gauche, Livres de parcours montagne/mer/plaine, Recteurs 5a/5b (images), iconographie complétée (icônes PNG publiques dans tools/gdoc, insérées via raw.githubusercontent.com). Jetons Émérites à 4 joueurs : 2/1/1 confirmé par l'utilisateur (doc aligné). Reste ouvert : quantités XX et « xxx » de l'exemple.
- Activation dynamique (16/12/2026) : les Professeurs sont activés un par un (tâche actNext dans engine.js), en relisant la rangée ; un Étudiant promu Professeur pendant l'Activation est activé à son tour si son ruban correspond. Test : tools/actnexttest.js. Phrase ajoutée à la règle (texte 91, ACT_NEW) et au Google Doc.

- 02/12/2026 : numéros des Recteurs 5 inversés à la demande de l'auteur : 5a = Chaire d'honneur (le Recteur s'active à chaque Activation), 5b = Fondateur (capacité du plateau ×2). Visuels définitifs fournis par l'auteur.
