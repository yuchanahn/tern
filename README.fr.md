[English](README.md) | [한국어](README.ko.md) | [简体中文](README.zh-CN.md) | [日本語](README.ja.md) | [Español](README.es.md) | [Português](README.pt-BR.md) | Français | [Deutsch](README.de.md) | [Русский](README.ru.md)

# Tern : un langage de programmation pour les LLM et les agents de code IA

**Tern est un langage de programmation conçu pour être écrit par des grands modèles de langage (LLM) et des agents de code IA, et non par des humains.** C'est du Python 3 compilé en code natif via C, enrichi de quelques formes abrégées qui économisent des tokens. Le compilateur est écrit en Tern lui-même et s'auto-héberge : il se construit à partir d'une graine C avec gcc seul et se reproduit à l'octet près.

La question de départ : si aucun humain ne lit jamais le code, quel langage permet à un modèle d'écrire un programme correct le plus vite, au moindre coût (le moins de tokens de sortie) et juste du premier coup ? Chaque version de Tern (v0 à v5) n'a été modifiée qu'en réponse à des résultats mesurés lors de campagnes d'évaluation, et toutes ces campagnes se trouvent dans ce dépôt.

- **Économe en tokens :** les solutions en Tern étaient de 2% à 23% plus courtes que le Python du même modèle dans 9 des 11 campagnes d'évaluation (voir Résultats).
- **Compatible avec Python :** 104 des 105 solutions Python écrites par les évaluateurs s'exécutent telles quelles en Tern.
- **Natif et rapide :** compilé en C avec un runtime Boehm GC et les grands entiers de GMP ; aucune limite de récursion, aucune limite sur le nombre de chiffres des entiers.
- **Compilateur auto-hébergé :** `compiler/ternc.tn` se compile lui-même en C et atteint un point fixe (étape 2 == étape 3).
- **Une spécification qui tient dans un prompt :** la référence complète du langage v5 (`v5/SPEC.md`) fait environ 1,800 tokens.

## Démarrage rapide
Nécessite gcc, libgc-dev, libgmp-dev et libpcre2-dev (Debian/Ubuntu : `apt install gcc libgc-dev libgmp-dev libpcre2-dev`).
```
git clone https://github.com/yuchanahn/tern && cd tern
sh compiler/build.sh             # builds the compiler from its C seed (about 20 s)
sh v5/tern prog.tn < input.txt   # compile (cached) and run
```
Un programme de fréquence des mots en Tern (50 tokens ; le même programme en Python idiomatique en compte 66) :
```
words = IN.lower().findall(r'[a-z]+')
for w, c in words.tally.items().sort(key=p => (-p[1], p[0])): print(w, c)
```
`IN` représente toute l'entrée standard, `x.f` est un appel par point qui se passe de parenthèses, `tally` compte les éléments, `p => ...` est une lambda. Le Python ordinaire fonctionne aussi tel quel. Pour apprendre Tern à un modèle, placez `v5/SPEC.md` dans son contexte.

## Résultats
Un même modèle performant a écrit des solutions à des jeux de problèmes inédits, en Tern et en Python. Les tokens sont comptés avec l'ancien tokenizer BPE de Claude, sans les commentaires ni les lignes vides. Le « seuil de rentabilité » est le nombre de problèmes qu'un même contexte doit contenir pour que les solutions plus courtes compensent les tokens de la spécification. Données brutes : `eval/<run>/metrics.md`, `metrics.json`, `FEEDBACK.md`.

| campagne | problèmes | du premier coup (Tern / Python) | tokens Tern / Python | ratio | tokens de la spéc. | seuil de rentabilité |
|---|---|---|---|---|---|---|
| v0-run1 (bench) | 25 | 25 / 25 | 3,747 / 4,321 | 0.87 | 2,303 | 100 |
| v1-run1 (bench) | 25 | 24 / 25 | 3,359 / 4,160 | 0.81 | 1,490 | 47 |
| v1-run1 (bench2) | 15 | 14 / 14 | 2,595 / 2,953 | 0.88 | 1,490 | 62 |
| v2-run1-b2 | 15 | 15 / 15 | 2,631 / 2,961 | 0.89 | 1,520 | 69 |
| v2-run1-b3 | 10 | 10 / 10 | 4,933 / 4,916 | 1.00 | 1,520 | n.d. |
| v3-run1-b3 | 10 | 10 / 10 | 4,141 / 4,759 | 0.87 | 1,807 | 29 |
| v3-run1-b4 | 10 | 9 / 9 | 5,708 / 6,893 | 0.83 | 1,807 | 15 |
| v4-run1-b4 | 10 | 9 / 9 | 5,614 / 6,572 | 0.85 | 1,692 | 18 |
| v4-run1-b5 | 10 | 10 / 10 | 8,917 / 11,561 | 0.77 | 1,692 | 6 |
| v5-run1-b4 | 10 | 9 / 9 | 6,791 / 6,572 | 1.03 | 1,781 | n.d. |
| v5-run1-b5 | 10 | 10 / 10 | 11,378 / 11,561 | 0.98 | 1,781 | 97 |

Ce que cela montre pour l'instant :
- La précision du premier coup a été identique dans toutes les campagnes. Avec un seul modèle performant et une sémantique de niveau Python dans les deux langages, les jeux de problèmes ne les ont pas départagés (`CHANGES.md` explique comment mesurer une vraie différence de précision).
- Tern a été plus court dans 9 des 11 campagnes, jusqu'à 23%. La v5 s'est rapprochée du Python ordinaire (classes, dataclasses, `Fraction`, f-strings uniquement), et l'évaluateur de la v5 a surtout écrit du Python ; les solutions v5 sont donc à peu près aussi longues que leurs équivalents Python.
- Les travaux à l'origine de la v4 (`research/`) ont montré que la syntaxe de surface est déjà proche du plancher en tokens avec un vrai tokenizer BPE : l'indentation à 1 espace, des mots-clés plus courts et une lambda implicite `it` ont chacun fait gagner moins de 1%. Les leviers qui comptent sont la précision du premier coup, la taille de la spécification et la couverture de la bibliothèque.

## FAQ
**Pourquoi ne pas simplement utiliser Python ?** Tern, c'est essentiellement du Python, et c'est voulu : un modèle écrit le code dans lequel il « pense » déjà. Tern ajoute des formes abrégées qui économisent des tokens là où le modèle est sûr de lui, supprime les limites de Python qui piègent les modèles (limite de récursion, limite de chiffres dans la conversion int vers str) et compile en code natif.

**Tern est-il destiné aux humains ?** Non. Il est optimisé pour la rapidité, le faible coût et la justesse avec lesquels un LLM l'écrit. Les humains peuvent bien sûr le lire, mais la lisibilité n'est pas un objectif.

**Quelle est sa rapidité ?** Lors de la campagne bench5 de la v5, le Tern compilé a été plus rapide que CPython sur 9 des 10 problèmes. Le total (1.98 s contre 1.64 s, test le plus lent par problème) a été dominé par un problème où les deux solutions utilisaient des algorithmes différents. Voir `eval/v5-run1-b5/FEEDBACK.md` et `CHANGES.md`.

**Que manque-t-il par rapport à Python ?** `with`, `async`, `match`, les paramètres `*args`/`**kw`, `decimal` et les objets itérateurs (`__next__`, `iter()`). Les générateurs s'exécutent immédiatement et renvoient une liste.

**Comment fournir Tern à un modèle ?** Collez `v5/SPEC.md` dans le prompt ou le prompt système et demandez du Tern. `EVAL_PROTOCOL.md` décrit précisément comment les campagnes d'évaluation ont été menées.

**Puis-je l'utiliser dans mes propres expériences ?** Oui, sous licence MIT. Si vous publiez des résultats, `CITATION.cff` indique comment le citer.

## Organisation du dépôt
- `vN/SPEC.md` — la référence du langage pour la version N (autonome ; c'est à partir d'elle qu'un modèle apprend Tern). Dernière version : `v5/`
- `v2/tern` … `v5/tern` — exécuteurs (v2–v4 s'exécutent avec `TERN_COMPAT=4`, l'ancienne règle d'interpolation des chaînes) (compilateur natif dans `compiler/`) ; `v0/`, `v1/` `tern.py` — les anciens interpréteurs Python, conservés à titre de référence
- `CHANGES.md` — ce qui a changé d'une version à l'autre, et pourquoi
- `bench/problems/<key>/` — jeu v0 : 25 tâches (faciles 01–08, moyennes 09–16, difficiles 17–25), `problem.md` + `tests/`
- `bench2/problems/<key>/` — jeu inédit : 15 tâches plus difficiles
- `bench3/problems/<key>/` — jeu inédit : 10 tâches où le langage lui-même constitue un risque (échappement, accolades, analyse syntaxique sans exceptions, dates, arithmétique avec dépassement circulaire, sorties formatées volumineuses)
- `bench4/problems/<key>/` — jeu inédit : 10 tâches longues et riches en règles, avec cas limites et grandes entrées (argent, calculatrice, justification, salles, carburant, cache, diff, VM, algèbre linéaire exacte, fichiers de configuration)
- `bench5/problems/<key>/` — jeu inédit : 10 simulations à état, un mini-interpréteur, des analyseurs syntaxiques, de l'arithmétique décimale, des récurrences de dates
- `research/` — mesures d'attribution des tokens et de réécriture de notation à l'origine de la v4
- `tools/runtests.py` — exécute un répertoire de solutions contre les tests
- `tools/metrics.py` — comptage des tokens (ancien tokenizer BPE de Claude, `tools/tok.py`), taux de réussite, tentatives
- `EVAL_PROTOCOL.md` — comment un évaluateur réalise une mesure
- `eval/<run>/` — campagnes de mesure
- `private/` — solutions de référence et générateurs de tests ; tenus à l'écart du dépôt public pour que les benchmarks ne soient pas contaminés

Exécuter un programme
```
sh compiler/build.sh                   # once per machine: builds the compiler from its C seed (~20 s, needs gcc, libgc, libgmp, libpcre2)
sh v5/tern prog.tn < input.txt         # compile (cached) and run
python3 v1/tern.py prog.tn < input.txt # the old v1 interpreter
```
Lancer les tests
```
python3 tools/runtests.py [--set bench|bench2|bench3|bench4|bench5] --lang tern --dir SOLDIR [keys...]   # uses the newest version's runner
python3 tools/runtests.py [--set bench|bench2|bench3|bench4|bench5] --lang py   --dir SOLDIR [keys...]
```
Compteur de tokens : `python3 tools/tok.py file...` (nécessite `tokenizers` 0.21.4 : `pip install tokenizers==0.21.4`, ou placez-le dans `tools/vendor/`).

## Compilateur natif
Un compilateur à runtime C écrit en Tern. Il se construit lui-même à partir d'une graine C avec gcc seul et se reproduit à l'identique. Voir `compiler/README.md`.

## Contribuer
Tout le monde est le bienvenu. Voici quelques contributions utiles :
- issues : bogues du compilateur ou du runtime, passages peu clairs de `v5/SPEC.md`, programmes qui devraient fonctionner mais ne fonctionnent pas
- pull requests : correctifs, code de runtime plus rapide, meilleurs messages d'erreur, davantage de tests
- nouveaux problèmes de benchmark (un `problem.md` accompagné de `tests/NN.in` / `tests/NN.out`)
- idées pour le langage : ce qui permettrait à un modèle d'écrire du Tern correct plus facilement du premier coup

Voir `CONTRIBUTING.md` pour bien démarrer.

## Soutenir le projet
Si Tern vous est utile, vous pouvez soutenir ce travail via [GitHub Sponsors](https://github.com/sponsors/yuchanahn). Les dons en cryptomonnaies sont également acceptés.

- Cryptomonnaies (EVM : Ethereum, Polygon, Arbitrum, Base, BNB Chain) : `0x2988Fbf745164e5b805AfF37d7aeF22c711409Ca`

## Licence
MIT. Voir `LICENSE`.
