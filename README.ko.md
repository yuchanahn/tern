[English](README.md) | 한국어 | [简体中文](README.zh-CN.md) | [日本語](README.ja.md) | [Español](README.es.md) | [Português](README.pt-BR.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Русский](README.ru.md)

# Tern: LLM과 AI 코딩 에이전트를 위한 프로그래밍 언어

**Tern은 사람이 아니라 대규모 언어 모델(LLM)과 AI 코딩 에이전트가 작성하도록 설계된 프로그래밍 언어입니다.** C를 거쳐 네이티브 코드로 컴파일되는 Python 3에, 토큰을 아껴 주는 몇 가지 축약형을 더한 언어입니다. 컴파일러는 Tern 자체로 작성되어 셀프 호스팅됩니다. gcc만으로 C 시드에서 빌드되며, 자기 자신을 바이트 단위까지 그대로 재현합니다.

출발점이 된 질문은 이렇습니다. 사람이 코드를 전혀 읽지 않는다면, 모델이 올바른 프로그램을 가장 빠르게, 가장 저렴하게(출력 토큰을 가장 적게), 그리고 첫 시도에 정확하게 작성할 수 있는 언어는 무엇일까? Tern의 각 버전(v0부터 v5까지)은 오직 평가 실행에서 측정된 결과에 따라서만 바뀌었고, 모든 실행 기록이 이 저장소에 들어 있습니다.

- **토큰 효율:** 11번의 평가 실행 중 9번에서, Tern 풀이가 같은 모델이 쓴 Python 풀이보다 2%에서 23%까지 짧았습니다(결과 참고).
- **Python 호환:** 평가자가 작성한 Python 풀이 105개 중 104개가 수정 없이 Tern으로 실행됩니다.
- **네이티브, 빠른 속도:** Boehm GC 런타임과 GMP 큰 정수를 사용해 C로 컴파일되며, 재귀 깊이 제한도 정수 자릿수 제한도 없습니다.
- **셀프 호스팅 컴파일러:** `compiler/ternc.tn`이 자기 자신을 C로 컴파일하며 고정점에 도달합니다(stage 2 == stage 3).
- **프롬프트에 들어갈 만큼 작은 스펙:** v5 언어 레퍼런스 전체(`v5/SPEC.md`)가 약 1,800 토큰입니다.

## 빠른 시작
gcc, libgc-dev, libgmp-dev, libpcre2-dev가 필요합니다(Debian/Ubuntu: `apt install gcc libgc-dev libgmp-dev libpcre2-dev`).
```
git clone https://github.com/yuchanahn/tern && cd tern
sh compiler/build.sh             # builds the compiler from its C seed (about 20 s)
sh v5/tern prog.tn < input.txt   # compile (cached) and run
```
Tern으로 작성한 단어 빈도 프로그램입니다(50 토큰. 같은 프로그램을 관용적인 Python으로 쓰면 66 토큰입니다):
```
words = IN.lower().findall(r'[a-z]+')
for w, c in words.tally.items().sort(key=p => (-p[1], p[0])): print(w, c)
```
`IN`은 표준 입력 전체이고, `x.f`는 괄호가 필요 없는 점 호출이며, `tally`는 항목 개수를 세고, `p => ...`는 람다입니다. 일반 Python 코드도 그대로 동작합니다. 모델에게 Tern을 가르치려면 `v5/SPEC.md`를 컨텍스트에 넣으세요.

## 결과
하나의 강력한 모델이 언어 설계에 쓰지 않은 홀드아웃 문제 세트에 대해 Tern과 Python 양쪽으로 풀이를 작성했습니다. 토큰은 레거시 Claude BPE 토크나이저로 세었고, 주석과 빈 줄은 제외했습니다. "손익분기점"은 더 짧은 풀이로 아낀 토큰이 스펙의 토큰 비용을 상쇄하려면 하나의 컨텍스트에 몇 문제가 들어가야 하는지를 뜻합니다. 원본 데이터: `eval/<run>/metrics.md`, `metrics.json`, `FEEDBACK.md`.

| 실행 | 문제 수 | 첫 시도 정답 (Tern / Python) | 토큰 Tern / Python | 비율 | 스펙 토큰 | 손익분기점 |
|---|---|---|---|---|---|---|
| v0-run1 (bench) | 25 | 25 / 25 | 3,747 / 4,321 | 0.87 | 2,303 | 100 |
| v1-run1 (bench) | 25 | 24 / 25 | 3,359 / 4,160 | 0.81 | 1,490 | 47 |
| v1-run1 (bench2) | 15 | 14 / 14 | 2,595 / 2,953 | 0.88 | 1,490 | 62 |
| v2-run1-b2 | 15 | 15 / 15 | 2,631 / 2,961 | 0.89 | 1,520 | 69 |
| v2-run1-b3 | 10 | 10 / 10 | 4,933 / 4,916 | 1.00 | 1,520 | 해당 없음 |
| v3-run1-b3 | 10 | 10 / 10 | 4,141 / 4,759 | 0.87 | 1,807 | 29 |
| v3-run1-b4 | 10 | 9 / 9 | 5,708 / 6,893 | 0.83 | 1,807 | 15 |
| v4-run1-b4 | 10 | 9 / 9 | 5,614 / 6,572 | 0.85 | 1,692 | 18 |
| v4-run1-b5 | 10 | 10 / 10 | 8,917 / 11,561 | 0.77 | 1,692 | 6 |
| v5-run1-b4 | 10 | 9 / 9 | 6,791 / 6,572 | 1.03 | 1,781 | 해당 없음 |
| v5-run1-b5 | 10 | 10 / 10 | 11,378 / 11,561 | 0.98 | 1,781 | 97 |

지금까지 알 수 있는 점:
- 첫 시도 정답률은 모든 실행에서 같았습니다. 하나의 강력한 모델을 쓰고 두 언어 모두 Python 수준의 의미론을 갖는 조건에서는, 문제 세트만으로 두 언어의 차이가 드러나지 않았습니다(실제 정답률 차이를 측정하는 방법은 `CHANGES.md`에서 다룹니다).
- Tern은 11번의 실행 중 9번에서 더 짧았고, 그 차이는 최대 23%였습니다. v5는 일반 Python에 더 가까워졌고(클래스, 데이터클래스, `Fraction`, f-문자열만 사용), v5 평가자가 대부분 Python식으로 작성했기 때문에 v5 풀이의 길이는 Python 풀이와 비슷합니다.
- v4의 바탕이 된 연구(`research/`)에 따르면, 실제 BPE 토크나이저 기준으로 표면 문법은 이미 토큰 하한에 가깝습니다. 1칸 들여쓰기, 더 짧은 키워드, 암묵적인 `it` 람다는 각각 1% 미만의 절감에 그쳤습니다. 정말 중요한 요인은 첫 시도 정답률, 스펙 크기, 라이브러리 지원 범위입니다.

## 자주 묻는 질문
**그냥 Python을 쓰면 안 되나요?** Tern은 대부분 Python이며, 이는 의도된 것입니다. 모델은 자신이 이미 "생각하는" 언어로 코드를 작성하기 때문입니다. Tern은 모델이 확신하는 부분에서 토큰을 아끼는 축약형을 더하고, 모델이 자주 걸려 넘어지는 Python의 제한(재귀 깊이 제한, int-str 변환 자릿수 제한)을 없애며, 네이티브 코드로 컴파일됩니다.

**Tern은 사람을 위한 언어인가요?** 아닙니다. LLM이 얼마나 빠르고, 저렴하고, 정확하게 작성할 수 있는지에 맞춰 최적화되어 있습니다. 사람이 읽는 것도 물론 환영하지만, 가독성은 목표가 아닙니다.

**얼마나 빠른가요?** v5 bench5 실행에서 컴파일된 Tern은 10문제 중 9문제에서 CPython보다 빨랐습니다. 합계(문제별 가장 느린 테스트 기준 1.98 s 대 1.64 s)는 두 풀이가 서로 다른 알고리즘을 쓴 한 문제가 대부분을 차지했습니다. `eval/v5-run1-b5/FEEDBACK.md`와 `CHANGES.md`를 참고하세요.

**Python에서 빠진 기능은 무엇인가요?** `with`, `async`, `match`, `*args`/`**kw` 매개변수, `decimal`, 그리고 이터레이터 객체(`__next__`, `iter()`)입니다. 제너레이터는 즉시 실행되어 리스트를 반환합니다.

**모델에게 Tern을 어떻게 알려 주나요?** `v5/SPEC.md`를 프롬프트나 시스템 프롬프트에 붙여 넣고 Tern으로 작성해 달라고 요청하세요. 평가 실행을 정확히 어떻게 진행했는지는 `EVAL_PROTOCOL.md`에 설명되어 있습니다.

**제 실험에 사용해도 되나요?** 네, MIT 라이선스에 따라 사용할 수 있습니다. 결과를 발표하신다면 인용 정보는 `CITATION.cff`에 있습니다.

## 저장소 구성
- `vN/SPEC.md` — 버전 N의 언어 레퍼런스(그 자체로 완결되어 있으며, 모델이 Tern을 배우는 자료). 최신: `v5/`
- `v2/tern` … `v5/tern` — 실행기(v2–v4는 예전 문자열 보간 규칙인 `TERN_COMPAT=4`로 실행)(네이티브 컴파일러는 `compiler/`에 있음); `v0/`, `v1/` `tern.py` — 예전 Python 인터프리터로, 참고용으로 남겨 둠
- `CHANGES.md` — 버전 간 변경 사항과 그 이유
- `bench/problems/<key>/` — v0 세트: 25개 과제(쉬움 01–08, 보통 09–16, 어려움 17–25), `problem.md` + `tests/`
- `bench2/problems/<key>/` — 홀드아웃 세트: 더 어려운 15개 과제
- `bench3/problems/<key>/` — 홀드아웃 세트: 언어 자체가 위험 요소가 되는 10개 과제(이스케이프, 중괄호, 예외 없는 파싱, 날짜, 오버플로 순환 산술, 대량의 서식 출력)
- `bench4/problems/<key>/` — 홀드아웃 세트: 예외 상황과 큰 입력이 있는, 길고 규칙이 많은 10개 과제(금액, 계산기, 양쪽 정렬, 방, 연료, 캐시, diff, VM, 정확한 선형대수, 설정 파일)
- `bench5/problems/<key>/` — 홀드아웃 세트: 상태 기반 시뮬레이션, 미니 인터프리터, 파서, 십진 산술, 날짜 반복 등 10개 과제
- `research/` — v4의 바탕이 된 토큰 기여도 및 표기법 재작성 측정
- `tools/runtests.py` — 풀이 디렉터리를 테스트에 대해 실행
- `tools/metrics.py` — 토큰 수(레거시 Claude BPE 토크나이저, `tools/tok.py`), 통과율, 시도 횟수
- `EVAL_PROTOCOL.md` — 평가자가 측정을 진행하는 방법
- `eval/<run>/` — 측정 실행 기록
- `private/` — 참조 풀이와 테스트 생성기. 벤치마크가 오염되지 않도록 공개 저장소에는 포함하지 않음

프로그램 실행
```
sh compiler/build.sh                   # once per machine: builds the compiler from its C seed (~20 s, needs gcc, libgc, libgmp, libpcre2)
sh v5/tern prog.tn < input.txt         # compile (cached) and run
python3 v1/tern.py prog.tn < input.txt # the old v1 interpreter
```
테스트 실행
```
python3 tools/runtests.py [--set bench|bench2|bench3|bench4|bench5] --lang tern --dir SOLDIR [keys...]   # uses the newest version's runner
python3 tools/runtests.py [--set bench|bench2|bench3|bench4|bench5] --lang py   --dir SOLDIR [keys...]
```
토큰 카운터: `python3 tools/tok.py file...` (`tokenizers` 0.21.4 필요: `pip install tokenizers==0.21.4`로 설치하거나 `tools/vendor/`에 넣어 두세요).

## 네이티브 컴파일러
Tern으로 작성된 C 런타임 기반 컴파일러입니다. gcc만으로 C 시드에서 자기 자신을 빌드하며, 자기 자신을 정확히 재현합니다. `compiler/README.md`를 참고하세요.

## 기여하기
누구든 참여를 환영합니다. 이런 기여가 특히 도움이 됩니다:
- 이슈: 컴파일러나 런타임의 버그, `v5/SPEC.md`에서 불명확한 부분, 동작해야 하는데 동작하지 않는 프로그램
- 풀 리퀘스트: 버그 수정, 더 빠른 런타임 코드, 더 나은 오류 메시지, 추가 테스트
- 새로운 벤치마크 문제(`problem.md`와 `tests/NN.in` / `tests/NN.out`)
- 언어 아이디어: 모델이 첫 시도에 올바르게 작성하기 쉽도록 Tern을 개선할 방법

시작하는 방법은 `CONTRIBUTING.md`를 참고하세요.

## 후원
Tern이 유용하셨다면 [GitHub Sponsors](https://github.com/sponsors/yuchanahn)를 통해 작업을 후원하실 수 있습니다. 암호화폐 후원도 받고 있습니다.

- 암호화폐 (EVM: Ethereum, Polygon, Arbitrum, Base, BNB Chain): `0x2988Fbf745164e5b805AfF37d7aeF22c711409Ca`

## 라이선스
MIT. `LICENSE`를 참고하세요.
