[English](README.md) | [한국어](README.ko.md) | [简体中文](README.zh-CN.md) | [日本語](README.ja.md) | [Español](README.es.md) | [Português](README.pt-BR.md) | [Français](README.fr.md) | Deutsch | [Русский](README.ru.md)

# Tern: eine Programmiersprache für LLMs und KI-Coding-Agenten

**Tern ist eine Programmiersprache, die dafür entworfen wurde, von großen Sprachmodellen (LLMs) und KI-Coding-Agenten geschrieben zu werden, nicht von Menschen.** Es ist Python 3, über C zu nativem Code kompiliert, ergänzt um einige Kurzformen, die Tokens sparen. Der Compiler ist in Tern selbst geschrieben und self-hosting: Er baut sich aus einem C-Seed allein mit gcc und reproduziert sich Byte für Byte.

Die Frage dahinter: Wenn nie ein Mensch den Code liest, mit welcher Sprache schreibt ein Modell ein korrektes Programm am schnellsten, am günstigsten (mit den wenigsten Ausgabe-Tokens) und gleich beim ersten Versuch richtig? Jede Version von Tern (v0 bis v5) wurde ausschließlich aufgrund gemessener Ergebnisse aus Evaluationsläufen geändert, und jeder dieser Läufe liegt in diesem Repository.

- **Token-effizient:** Tern-Lösungen waren in 9 von 11 Evaluationsläufen 2% bis 23% kürzer als der Python-Code desselben Modells (siehe Ergebnisse).
- **Python-kompatibel:** 104 von 105 Python-Lösungen, die Evaluatoren geschrieben haben, laufen unverändert als Tern.
- **Nativ und schnell:** kompiliert nach C mit einer Boehm-GC-Laufzeit und GMP-Ganzzahlen beliebiger Größe; kein Rekursionslimit, kein Limit für die Stellenzahl von Ganzzahlen.
- **Self-hosting-Compiler:** `compiler/ternc.tn` kompiliert sich selbst nach C und erreicht einen Fixpunkt (Stufe 2 == Stufe 3).
- **Spezifikation klein genug für einen Prompt:** Die gesamte Sprachreferenz von v5 (`v5/SPEC.md`) umfasst etwa 1,800 Tokens.

## Schnellstart
Benötigt gcc, libgc-dev, libgmp-dev und libpcre2-dev (Debian/Ubuntu: `apt install gcc libgc-dev libgmp-dev libpcre2-dev`).
```
git clone https://github.com/yuchanahn/tern && cd tern
sh compiler/build.sh             # builds the compiler from its C seed (about 20 s)
sh v5/tern prog.tn < input.txt   # compile (cached) and run
```
Ein Programm zur Worthäufigkeit in Tern (50 Tokens; dasselbe Programm in idiomatischem Python hat 66):
```
words = IN.lower().findall(r'[a-z]+')
for w, c in words.tally.items().sort(key=p => (-p[1], p[0])): print(w, c)
```
`IN` ist die gesamte Standardeingabe, `x.f` ist ein Punktaufruf ohne Klammern, `tally` zählt Elemente, `p => ...` ist ein Lambda. Normales Python funktioniert ebenfalls unverändert. Um einem Modell Tern beizubringen, gib ihm `v5/SPEC.md` in den Kontext.

## Ergebnisse
Ein und dasselbe leistungsstarke Modell hat Lösungen für zurückgehaltene Aufgabensätze sowohl in Tern als auch in Python geschrieben. Die Tokens werden mit dem älteren BPE-Tokenizer von Claude gezählt, ohne Kommentare und Leerzeilen. „Break-even“ gibt an, wie viele Aufgaben ein einzelner Kontext enthalten muss, damit die kürzeren Lösungen die Tokens der Spezifikation wieder einspielen. Rohdaten: `eval/<run>/metrics.md`, `metrics.json`, `FEEDBACK.md`.

| Lauf | Aufgaben | erster Versuch (Tern / Python) | Tokens Tern / Python | Verhältnis | Spec-Tokens | Break-even |
|---|---|---|---|---|---|---|
| v0-run1 (bench) | 25 | 25 / 25 | 3,747 / 4,321 | 0.87 | 2,303 | 100 |
| v1-run1 (bench) | 25 | 24 / 25 | 3,359 / 4,160 | 0.81 | 1,490 | 47 |
| v1-run1 (bench2) | 15 | 14 / 14 | 2,595 / 2,953 | 0.88 | 1,490 | 62 |
| v2-run1-b2 | 15 | 15 / 15 | 2,631 / 2,961 | 0.89 | 1,520 | 69 |
| v2-run1-b3 | 10 | 10 / 10 | 4,933 / 4,916 | 1.00 | 1,520 | k. A. |
| v3-run1-b3 | 10 | 10 / 10 | 4,141 / 4,759 | 0.87 | 1,807 | 29 |
| v3-run1-b4 | 10 | 9 / 9 | 5,708 / 6,893 | 0.83 | 1,807 | 15 |
| v4-run1-b4 | 10 | 9 / 9 | 5,614 / 6,572 | 0.85 | 1,692 | 18 |
| v4-run1-b5 | 10 | 10 / 10 | 8,917 / 11,561 | 0.77 | 1,692 | 6 |
| v5-run1-b4 | 10 | 9 / 9 | 6,791 / 6,572 | 1.03 | 1,781 | k. A. |
| v5-run1-b5 | 10 | 10 / 10 | 11,378 / 11,561 | 0.98 | 1,781 | 97 |

Was sich bisher zeigt:
- Die Trefferquote beim ersten Versuch war in jedem Lauf gleich. Mit einem einzigen leistungsstarken Modell und Semantik auf Python-Niveau in beiden Sprachen haben die Aufgabensätze die beiden nicht unterschieden (`CHANGES.md` erläutert, wie sich ein echter Unterschied in der Trefferquote messen ließe).
- Tern war in 9 von 11 Läufen kürzer, um bis zu 23%. v5 ist näher an normales Python herangerückt (Klassen, Dataclasses, `Fraction`, nur noch f-Strings), und der Evaluator von v5 hat überwiegend Python geschrieben, daher sind v5-Lösungen etwa so lang wie die Python-Lösungen.
- Die Untersuchungen hinter v4 (`research/`) haben ergeben, dass die Oberflächensyntax mit einem echten BPE-Tokenizer bereits nahe am Token-Minimum liegt: Einrückung mit 1 Leerzeichen, kürzere Schlüsselwörter und ein implizites `it`-Lambda sparten jeweils weniger als 1%. Die Hebel, die zählen, sind die Trefferquote beim ersten Versuch, die Größe der Spezifikation und der Umfang der Bibliothek.

## FAQ
**Warum nicht einfach Python verwenden?** Tern ist größtenteils Python, und das ist gewollt: Ein Modell schreibt den Code, in dem es ohnehin schon „denkt“. Tern ergänzt Kurzformen, die dort Tokens sparen, wo sich das Modell sicher ist, beseitigt Python-Limits, über die Modelle stolpern (Rekursionslimit, Stellenlimit bei der Umwandlung von int in str), und kompiliert zu nativem Code.

**Ist Tern für Menschen gedacht?** Nein. Es ist darauf optimiert, wie schnell, günstig und korrekt ein LLM es schreibt. Menschen dürfen es gern lesen, aber Lesbarkeit ist kein Ziel.

**Wie schnell ist es?** Im bench5-Lauf von v5 war kompiliertes Tern bei 9 von 10 Aufgaben schneller als CPython. Die Gesamtzeit (1.98 s gegenüber 1.64 s, jeweils der langsamste Test pro Aufgabe) wurde von einer Aufgabe dominiert, bei der die beiden Lösungen unterschiedliche Algorithmen verwendeten. Siehe `eval/v5-run1-b5/FEEDBACK.md` und `CHANGES.md`.

**Was fehlt gegenüber Python?** `with`, `async`, `match`, `*args`/`**kw`-Parameter, `decimal` und Iterator-Objekte (`__next__`, `iter()`). Generatoren werden sofort ausgewertet und geben eine Liste zurück.

**Wie gebe ich einem Modell Tern?** Füge `v5/SPEC.md` in den Prompt oder System-Prompt ein und bitte um Tern. `EVAL_PROTOCOL.md` beschreibt genau, wie die Evaluationsläufe durchgeführt wurden.

**Kann ich es für eigene Experimente verwenden?** Ja, unter der MIT-Lizenz. Wenn du Ergebnisse veröffentlichst, findest du in `CITATION.cff` die Angaben zum Zitieren.

## Aufbau des Repositorys
- `vN/SPEC.md` — die Sprachreferenz für Version N (in sich abgeschlossen; daraus lernt ein Modell Tern). Aktuell: `v5/`
- `v2/tern` … `v5/tern` — Runner (v2–v4 laufen mit `TERN_COMPAT=4`, der alten Regel für String-Interpolation) (nativer Compiler in `compiler/`); `v0/`, `v1/` `tern.py` — die alten Python-Interpreter, als Referenz aufbewahrt
- `CHANGES.md` — was sich zwischen den Versionen geändert hat und warum
- `bench/problems/<key>/` — v0-Satz: 25 Aufgaben (leicht 01–08, mittel 09–16, schwer 17–25), `problem.md` + `tests/`
- `bench2/problems/<key>/` — zurückgehaltener Satz: 15 schwierigere Aufgaben
- `bench3/problems/<key>/` — zurückgehaltener Satz: 10 Aufgaben, bei denen die Sprache selbst ein Risiko darstellt (Escaping, Klammern, Parsen ohne Exceptions, Datumsangaben, Arithmetik mit Überlauf, große formatierte Ausgaben)
- `bench4/problems/<key>/` — zurückgehaltener Satz: 10 lange, regelintensive Aufgaben mit Randfällen und großen Eingaben (Geldbeträge, Taschenrechner, Blocksatz, Räume, Treibstoff, Cache, Diff, VM, exakte lineare Algebra, Konfigurationsdateien)
- `bench5/problems/<key>/` — zurückgehaltener Satz: 10 zustandsbehaftete Simulationen, ein Mini-Interpreter, Parser, Dezimalarithmetik, wiederkehrende Termine
- `research/` — Messungen zur Token-Zuordnung und zum Umschreiben der Notation, die v4 zugrunde liegen
- `tools/runtests.py` — führt ein Verzeichnis mit Lösungen gegen die Tests aus
- `tools/metrics.py` — Token-Zählung (älterer BPE-Tokenizer von Claude, `tools/tok.py`), Erfolgsquoten, Versuche
- `EVAL_PROTOCOL.md` — wie ein Evaluator eine Messung durchführt
- `eval/<run>/` — Messläufe
- `private/` — Referenzlösungen und Testgeneratoren; nicht im öffentlichen Repository, damit die Benchmarks nicht kontaminiert werden

Ein Programm ausführen
```
sh compiler/build.sh                   # once per machine: builds the compiler from its C seed (~20 s, needs gcc, libgc, libgmp, libpcre2)
sh v5/tern prog.tn < input.txt         # compile (cached) and run
python3 v1/tern.py prog.tn < input.txt # the old v1 interpreter
```
Tests ausführen
```
python3 tools/runtests.py [--set bench|bench2|bench3|bench4|bench5] --lang tern --dir SOLDIR [keys...]   # uses the newest version's runner
python3 tools/runtests.py [--set bench|bench2|bench3|bench4|bench5] --lang py   --dir SOLDIR [keys...]
```
Token-Zähler: `python3 tools/tok.py file...` (benötigt `tokenizers` 0.21.4: `pip install tokenizers==0.21.4`, oder lege es in `tools/vendor/` ab).

## Nativer Compiler
Ein in Tern geschriebener Compiler mit C-Laufzeit. Er baut sich aus einem C-Seed allein mit gcc und reproduziert sich exakt. Siehe `compiler/README.md`.

## Mitwirken
Jede und jeder ist herzlich eingeladen mitzumachen. Hilfreiche Beiträge sind zum Beispiel:
- Issues: Fehler im Compiler oder in der Laufzeit, unklare Stellen in `v5/SPEC.md`, Programme, die funktionieren sollten, es aber nicht tun
- Pull Requests: Fehlerbehebungen, schnellerer Laufzeitcode, bessere Fehlermeldungen, mehr Tests
- neue Benchmark-Aufgaben (eine `problem.md` plus `tests/NN.in` / `tests/NN.out`)
- Ideen für die Sprache: was es einem Modell leichter machen würde, Tern gleich beim ersten Mal korrekt zu schreiben

Wie du loslegst, steht in `CONTRIBUTING.md`.

## Unterstützung
Wenn dir Tern nützt, kannst du die Arbeit über [GitHub Sponsors](https://github.com/sponsors/yuchanahn) unterstützen. Spenden in Kryptowährungen werden ebenfalls angenommen.

- Krypto (EVM: Ethereum, Polygon, Arbitrum, Base, BNB Chain): `0x2988Fbf745164e5b805AfF37d7aeF22c711409Ca`

## Lizenz
MIT. Siehe `LICENSE`.
