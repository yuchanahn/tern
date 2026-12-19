[English](README.md) | [한국어](README.ko.md) | [简体中文](README.zh-CN.md) | [日本語](README.ja.md) | [Español](README.es.md) | Português | [Français](README.fr.md) | [Deutsch](README.de.md) | [Русский](README.ru.md)

# Tern: uma linguagem de programação para LLMs e agentes de programação com IA

**Tern é uma linguagem de programação feita para ser escrita por grandes modelos de linguagem (LLMs) e agentes de programação com IA, não por pessoas.** É Python 3 compilado para código nativo via C, mais algumas formas abreviadas que economizam tokens. O compilador é escrito no próprio Tern e é auto-hospedado: ele é construído a partir de uma semente em C usando apenas o gcc e se reproduz byte a byte.

A pergunta por trás do projeto: se nenhum humano jamais vai ler o código, qual linguagem permite que um modelo escreva um programa correto da forma mais rápida, mais barata (com menos tokens de saída) e acertando de primeira? Cada versão do Tern (da v0 à v5) foi alterada apenas em resposta a resultados medidos em rodadas de avaliação, e todas essas rodadas estão neste repositório.

- **Eficiente em tokens:** as soluções em Tern foram de 2% a 23% mais curtas que o Python do mesmo modelo em 9 de 11 rodadas de avaliação (veja Resultados).
- **Compatível com Python:** 104 de 105 soluções em Python escritas pelos avaliadores rodam sem alterações como Tern.
- **Nativo e rápido:** compilado para C com um runtime baseado em Boehm GC e inteiros grandes do GMP; sem limite de recursão e sem limite de dígitos em inteiros.
- **Compilador auto-hospedado:** `compiler/ternc.tn` compila a si mesmo para C e atinge um ponto fixo (estágio 2 == estágio 3).
- **Especificação que cabe em um prompt:** a referência completa da linguagem v5 (`v5/SPEC.md`) tem cerca de 1,800 tokens.

## Início rápido
Requer gcc, libgc-dev, libgmp-dev e libpcre2-dev (Debian/Ubuntu: `apt install gcc libgc-dev libgmp-dev libpcre2-dev`).
```
git clone https://github.com/yuchanahn/tern && cd tern
sh compiler/build.sh             # builds the compiler from its C seed (about 20 s)
sh v5/tern prog.tn < input.txt   # compile (cached) and run
```
Um programa de frequência de palavras em Tern (50 tokens; o mesmo programa em Python idiomático tem 66):
```
words = IN.lower().findall(r'[a-z]+')
for w, c in words.tally.items().sort(key=p => (-p[1], p[0])): print(w, c)
```
`IN` é toda a entrada padrão, `x.f` é uma chamada com ponto que dispensa parênteses, `tally` conta itens e `p => ...` é uma lambda. Python comum também funciona do jeito que está escrito. Para ensinar Tern a um modelo, coloque `v5/SPEC.md` no contexto dele.

## Resultados
Um único modelo forte escreveu soluções para conjuntos de problemas reservados, tanto em Tern quanto em Python. Os tokens são contados com o tokenizador BPE legado do Claude, sem comentários e linhas em branco. O "ponto de equilíbrio" é quantos problemas um mesmo contexto precisa conter para que as soluções mais curtas compensem os tokens da especificação. Dados brutos: `eval/<run>/metrics.md`, `metrics.json`, `FEEDBACK.md`.

| rodada | problemas | de primeira (Tern / Python) | tokens Tern / Python | razão | tokens da especificação | ponto de equilíbrio |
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

O que os dados mostram até agora:
- A taxa de acerto de primeira foi igual em todas as rodadas. Com um único modelo forte e semântica no nível do Python nas duas linguagens, os conjuntos não conseguiram diferenciá-las (`CHANGES.md` discute como medir uma diferença real de acerto).
- O Tern foi mais curto em 9 de 11 rodadas, em até 23%. A v5 se aproximou do Python comum (classes, dataclasses, `Fraction`, apenas f-strings), e o avaliador da v5 escreveu principalmente Python, então as soluções da v5 têm mais ou menos o mesmo tamanho das de Python.
- A pesquisa que embasou a v4 (`research/`) concluiu que a sintaxe de superfície já está perto do piso de tokens com um tokenizador BPE real: indentação de 1 espaço, palavras-chave mais curtas e uma lambda implícita `it` economizaram, cada uma, menos de 1%. As alavancas que importam são o acerto de primeira, o tamanho da especificação e a cobertura da biblioteca.

## Perguntas frequentes
**Por que não usar Python simplesmente?** O Tern é, em grande parte, Python, e isso é proposital: um modelo escreve o código em que ele já "pensa". O Tern acrescenta formas abreviadas que economizam tokens onde o modelo tem segurança, remove limites do Python que atrapalham os modelos (limite de recursão, limite de dígitos na conversão de int para str) e compila para código nativo.

**O Tern é feito para humanos?** Não. Ele é otimizado para a velocidade, o baixo custo e a correção com que um LLM o escreve. Humanos são bem-vindos para lê-lo, mas legibilidade não é um objetivo.

**Quão rápido ele é?** Na rodada bench5 da v5, o Tern compilado foi mais rápido que o CPython em 9 de 10 problemas. O total (1.98 s contra 1.64 s, considerando o teste mais lento de cada problema) foi dominado por um problema em que as duas soluções usaram algoritmos diferentes. Veja `eval/v5-run1-b5/FEEDBACK.md` e `CHANGES.md`.

**O que falta em relação ao Python?** `with`, `async`, `match`, parâmetros `*args`/`**kw`, `decimal` e objetos iteradores (`__next__`, `iter()`). Geradores são executados de forma imediata e retornam uma lista.

**Como eu passo o Tern para um modelo?** Cole `v5/SPEC.md` no prompt ou no prompt de sistema e peça código em Tern. `EVAL_PROTOCOL.md` descreve exatamente como as rodadas de avaliação foram feitas.

**Posso usá-lo nos meus próprios experimentos?** Sim, sob a licença MIT. Se você publicar resultados, `CITATION.cff` traz os dados para citação.

## Estrutura do repositório
- `vN/SPEC.md` — a referência da linguagem para a versão N (autocontida; é com ela que um modelo aprende Tern). Mais recente: `v5/`
- `v2/tern` … `v5/tern` — executores (v2–v4 rodam com `TERN_COMPAT=4`, a antiga regra de interpolação de strings) (o compilador nativo fica em `compiler/`); `v0/`, `v1/` `tern.py` — os antigos interpretadores em Python, mantidos como referência
- `CHANGES.md` — o que mudou entre as versões e por quê
- `bench/problems/<key>/` — conjunto v0: 25 tarefas (fáceis 01–08, médias 09–16, difíceis 17–25), `problem.md` + `tests/`
- `bench2/problems/<key>/` — conjunto reservado: 15 tarefas mais difíceis
- `bench3/problems/<key>/` — conjunto reservado: 10 tarefas em que a própria linguagem é um risco (escapes, chaves, parsing sem exceções, datas, aritmética com estouro circular, saídas grandes formatadas)
- `bench4/problems/<key>/` — conjunto reservado: 10 tarefas longas e cheias de regras, com casos extremos e entradas grandes (dinheiro, calculadora, justificação de texto, salas, combustível, cache, diff, VM, álgebra linear exata, arquivos de configuração)
- `bench5/problems/<key>/` — conjunto reservado: 10 simulações com estado, um mini interpretador, parsers, aritmética decimal, recorrência de datas
- `research/` — medições de atribuição de tokens e de reescrita de notação que embasaram a v4
- `tools/runtests.py` — roda um diretório de soluções contra os testes
- `tools/metrics.py` — contagem de tokens (tokenizador BPE legado do Claude, `tools/tok.py`), taxas de aprovação, tentativas
- `EVAL_PROTOCOL.md` — como um avaliador realiza uma medição
- `eval/<run>/` — rodadas de medição
- `private/` — soluções de referência e geradores de testes; mantidos fora do repositório público para que os benchmarks não sejam contaminados

Rodar um programa
```
sh compiler/build.sh                   # once per machine: builds the compiler from its C seed (~20 s, needs gcc, libgc, libgmp, libpcre2)
sh v5/tern prog.tn < input.txt         # compile (cached) and run
python3 v1/tern.py prog.tn < input.txt # the old v1 interpreter
```
Rodar os testes
```
python3 tools/runtests.py [--set bench|bench2|bench3|bench4|bench5] --lang tern --dir SOLDIR [keys...]   # uses the newest version's runner
python3 tools/runtests.py [--set bench|bench2|bench3|bench4|bench5] --lang py   --dir SOLDIR [keys...]
```
Contador de tokens: `python3 tools/tok.py file...` (requer `tokenizers` 0.21.4: `pip install tokenizers==0.21.4`, ou coloque-o em `tools/vendor/`).

## Compilador nativo
Um compilador com runtime em C escrito em Tern. Ele se constrói a partir de uma semente em C usando apenas o gcc e se reproduz com exatidão. Veja `compiler/README.md`.

## Como contribuir
Qualquer pessoa é bem-vinda para participar. Contribuições úteis incluem:
- issues: bugs no compilador ou no runtime, trechos pouco claros em `v5/SPEC.md`, programas que deveriam funcionar e não funcionam
- pull requests: correções, código de runtime mais rápido, mensagens de erro melhores, mais testes
- novos problemas de benchmark (um `problem.md` mais `tests/NN.in` / `tests/NN.out`)
- ideias para a linguagem: o que tornaria mais fácil para um modelo escrever Tern corretamente de primeira

Veja `CONTRIBUTING.md` para saber como começar.

## Apoio
Se o Tern for útil para você, é possível apoiar o trabalho pelo [GitHub Sponsors](https://github.com/sponsors/yuchanahn). Doações em criptomoedas também são aceitas.

- Criptomoedas (EVM: Ethereum, Polygon, Arbitrum, Base, BNB Chain): `0x2988Fbf745164e5b805AfF37d7aeF22c711409Ca`

## Licença
MIT. Veja `LICENSE`.
