[English](README.md) | [한국어](README.ko.md) | [简体中文](README.zh-CN.md) | [日本語](README.ja.md) | Español | [Português](README.pt-BR.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Русский](README.ru.md)

# Tern: un lenguaje de programación para LLMs y agentes de programación con IA

**Tern es un lenguaje de programación pensado para que lo escriban modelos de lenguaje de gran tamaño (LLMs) y agentes de programación con IA, no personas.** Es Python 3 compilado a código nativo a través de C, más unas pocas formas abreviadas que ahorran tokens. El compilador está escrito en el propio Tern y es autoalojado: se construye a partir de una semilla en C usando solo gcc y se reproduce a sí mismo byte a byte.

La pregunta que hay detrás: si ningún humano va a leer nunca el código, ¿qué lenguaje permite que un modelo escriba un programa correcto de la forma más rápida, más barata (con menos tokens de salida) y acertando al primer intento? Cada versión de Tern (de v0 a v5) se modificó únicamente en respuesta a resultados medidos en ejecuciones de evaluación, y todas esas ejecuciones están en este repositorio.

- **Eficiente en tokens:** las soluciones en Tern fueron entre un 2% y un 23% más cortas que el Python del mismo modelo en 9 de 11 ejecuciones de evaluación (ver Resultados).
- **Compatible con Python:** 104 de 105 soluciones en Python escritas por los evaluadores funcionan sin cambios como Tern.
- **Nativo y rápido:** se compila a C con un runtime basado en Boehm GC y enteros grandes de GMP; sin límite de recursión ni límite de dígitos en los enteros.
- **Compilador autoalojado:** `compiler/ternc.tn` se compila a sí mismo a C y alcanza un punto fijo (etapa 2 == etapa 3).
- **Una especificación que cabe en un prompt:** la referencia completa del lenguaje v5 (`v5/SPEC.md`) ocupa unos 1,800 tokens.

## Inicio rápido
Requiere gcc, libgc-dev, libgmp-dev y libpcre2-dev (Debian/Ubuntu: `apt install gcc libgc-dev libgmp-dev libpcre2-dev`).
```
git clone https://github.com/yuchanahn/tern && cd tern
sh compiler/build.sh             # builds the compiler from its C seed (about 20 s)
sh v5/tern prog.tn < input.txt   # compile (cached) and run
```
Un programa de frecuencia de palabras en Tern (50 tokens; el mismo programa en Python idiomático ocupa 66):
```
words = IN.lower().findall(r'[a-z]+')
for w, c in words.tally.items().sort(key=p => (-p[1], p[0])): print(w, c)
```
`IN` es toda la entrada estándar, `x.f` es una llamada con punto que no necesita paréntesis, `tally` cuenta elementos y `p => ...` es una lambda. El Python normal también funciona tal cual. Para enseñarle Tern a un modelo, pon `v5/SPEC.md` en su contexto.

## Resultados
Un único modelo potente escribió soluciones para conjuntos de problemas reservados, tanto en Tern como en Python. Los tokens se cuentan con el tokenizador BPE heredado de Claude, sin comentarios ni líneas en blanco. El "punto de equilibrio" es cuántos problemas debe contener un mismo contexto para que las soluciones más cortas compensen los tokens de la especificación. Datos en bruto: `eval/<run>/metrics.md`, `metrics.json`, `FEEDBACK.md`.

| ejecución | problemas | primer intento (Tern / Python) | tokens Tern / Python | proporción | tokens de la especificación | punto de equilibrio |
|---|---|---|---|---|---|---|
| v0-run1 (bench) | 25 | 25 / 25 | 3,747 / 4,321 | 0.87 | 2,303 | 100 |
| v1-run1 (bench) | 25 | 24 / 25 | 3,359 / 4,160 | 0.81 | 1,490 | 47 |
| v1-run1 (bench2) | 15 | 14 / 14 | 2,595 / 2,953 | 0.88 | 1,490 | 62 |
| v2-run1-b2 | 15 | 15 / 15 | 2,631 / 2,961 | 0.89 | 1,520 | 69 |
| v2-run1-b3 | 10 | 10 / 10 | 4,933 / 4,916 | 1.00 | 1,520 | n/d |
| v3-run1-b3 | 10 | 10 / 10 | 4,141 / 4,759 | 0.87 | 1,807 | 29 |
| v3-run1-b4 | 10 | 9 / 9 | 5,708 / 6,893 | 0.83 | 1,807 | 15 |
| v4-run1-b4 | 10 | 9 / 9 | 5,614 / 6,572 | 0.85 | 1,692 | 18 |
| v4-run1-b5 | 10 | 10 / 10 | 8,917 / 11,561 | 0.77 | 1,692 | 6 |
| v5-run1-b4 | 10 | 9 / 9 | 6,791 / 6,572 | 1.03 | 1,781 | n/d |
| v5-run1-b5 | 10 | 10 / 10 | 11,378 / 11,561 | 0.98 | 1,781 | 97 |

Lo que muestran los datos hasta ahora:
- La precisión al primer intento ha sido igual en todas las ejecuciones. Con un único modelo potente y semántica al nivel de Python en ambos lenguajes, los conjuntos no lograron distinguirlos (`CHANGES.md` analiza cómo medir una diferencia real de precisión).
- Tern fue más corto en 9 de 11 ejecuciones, hasta un 23%. v5 se acercó más al Python normal (clases, dataclasses, `Fraction`, solo f-strings) y el evaluador de v5 escribió sobre todo Python, así que las soluciones de v5 tienen aproximadamente la misma longitud que las de Python.
- La investigación que dio lugar a v4 (`research/`) encontró que la sintaxis superficial ya está cerca del mínimo de tokens con un tokenizador BPE real: la sangría de 1 espacio, las palabras clave más cortas y una lambda implícita `it` ahorraron cada una menos de un 1%. Las palancas que importan son la precisión al primer intento, el tamaño de la especificación y la cobertura de la biblioteca.

## Preguntas frecuentes
**¿Por qué no usar Python sin más?** Tern es, en su mayor parte, Python, y eso es intencionado: un modelo escribe el código en el que ya "piensa". Tern añade formas abreviadas que ahorran tokens donde el modelo va sobre seguro, elimina límites de Python que hacen tropezar a los modelos (límite de recursión, límite de dígitos en la conversión de int a str) y compila a código nativo.

**¿Está Tern pensado para humanos?** No. Está optimizado para la rapidez, el bajo coste y la corrección con que lo escribe un LLM. Los humanos pueden leerlo, por supuesto, pero la legibilidad no es un objetivo.

**¿Qué tan rápido es?** En la ejecución bench5 de v5, Tern compilado fue más rápido que CPython en 9 de 10 problemas. El total (1.98 s frente a 1.64 s, tomando la prueba más lenta de cada problema) estuvo dominado por un problema en el que las dos soluciones usaban algoritmos distintos. Consulta `eval/v5-run1-b5/FEEDBACK.md` y `CHANGES.md`.

**¿Qué le falta respecto a Python?** `with`, `async`, `match`, los parámetros `*args`/`**kw`, `decimal` y los objetos iteradores (`__next__`, `iter()`). Los generadores se ejecutan de forma inmediata y devuelven una lista.

**¿Cómo le doy Tern a un modelo?** Pega `v5/SPEC.md` en el prompt o en el prompt de sistema y pídele que escriba en Tern. `EVAL_PROTOCOL.md` describe exactamente cómo se hicieron las ejecuciones de evaluación.

**¿Puedo usarlo en mis propios experimentos?** Sí, bajo la licencia MIT. Si publicas resultados, `CITATION.cff` contiene los datos para citarlo.

## Estructura del repositorio
- `vN/SPEC.md` — la referencia del lenguaje para la versión N (autocontenida; es de donde un modelo aprende Tern). La más reciente: `v5/`
- `v2/tern` … `v5/tern` — ejecutores (v2–v4 se ejecutan con `TERN_COMPAT=4`, la antigua regla de interpolación de cadenas) (el compilador nativo está en `compiler/`); `v0/`, `v1/` `tern.py` — los antiguos intérpretes en Python, conservados como referencia
- `CHANGES.md` — qué cambió entre versiones y por qué
- `bench/problems/<key>/` — conjunto v0: 25 tareas (fáciles 01–08, intermedias 09–16, difíciles 17–25), `problem.md` + `tests/`
- `bench2/problems/<key>/` — conjunto reservado: 15 tareas más difíciles
- `bench3/problems/<key>/` — conjunto reservado: 10 tareas en las que el propio lenguaje es un riesgo (escapes, llaves, análisis sin excepciones, fechas, aritmética con desbordamiento circular, salidas grandes con formato)
- `bench4/problems/<key>/` — conjunto reservado: 10 tareas largas y cargadas de reglas, con casos límite y entradas grandes (dinero, calculadora, justificación de texto, salas, combustible, caché, diff, VM, álgebra lineal exacta, archivos de configuración)
- `bench5/problems/<key>/` — conjunto reservado: 10 simulaciones con estado, un mini intérprete, analizadores sintácticos, aritmética decimal, recurrencia de fechas
- `research/` — mediciones de atribución de tokens y de reescritura de notación que dieron lugar a v4
- `tools/runtests.py` — ejecuta un directorio de soluciones contra las pruebas
- `tools/metrics.py` — recuentos de tokens (tokenizador BPE heredado de Claude, `tools/tok.py`), tasas de acierto, intentos
- `EVAL_PROTOCOL.md` — cómo realiza un evaluador una medición
- `eval/<run>/` — ejecuciones de medición
- `private/` — soluciones de referencia y generadores de pruebas; se mantienen fuera del repositorio público para que los benchmarks no se contaminen

Ejecutar un programa
```
sh compiler/build.sh                   # once per machine: builds the compiler from its C seed (~20 s, needs gcc, libgc, libgmp, libpcre2)
sh v5/tern prog.tn < input.txt         # compile (cached) and run
python3 v1/tern.py prog.tn < input.txt # the old v1 interpreter
```
Ejecutar las pruebas
```
python3 tools/runtests.py [--set bench|bench2|bench3|bench4|bench5] --lang tern --dir SOLDIR [keys...]   # uses the newest version's runner
python3 tools/runtests.py [--set bench|bench2|bench3|bench4|bench5] --lang py   --dir SOLDIR [keys...]
```
Contador de tokens: `python3 tools/tok.py file...` (requiere `tokenizers` 0.21.4: `pip install tokenizers==0.21.4`, o colócalo en `tools/vendor/`).

## Compilador nativo
Un compilador con runtime en C escrito en Tern. Se construye a sí mismo a partir de una semilla en C usando solo gcc y se reproduce exactamente. Consulta `compiler/README.md`.

## Cómo contribuir
Cualquiera es bienvenido a participar. Algunas contribuciones útiles:
- issues: errores en el compilador o el runtime, puntos poco claros en `v5/SPEC.md`, programas que deberían funcionar y no funcionan
- pull requests: correcciones, código de runtime más rápido, mejores mensajes de error, más pruebas
- nuevos problemas de benchmark (un `problem.md` más `tests/NN.in` / `tests/NN.out`)
- ideas para el lenguaje: qué haría que a un modelo le resultara más fácil escribir Tern correctamente al primer intento

Consulta `CONTRIBUTING.md` para saber cómo empezar.

## Apoyo
Si Tern te resulta útil, puedes apoyar el trabajo a través de [GitHub Sponsors](https://github.com/sponsors/yuchanahn). También se aceptan donaciones en criptomonedas.

- Criptomonedas (EVM: Ethereum, Polygon, Arbitrum, Base, BNB Chain): `0x2988Fbf745164e5b805AfF37d7aeF22c711409Ca`

## Licencia
MIT. Consulta `LICENSE`.
