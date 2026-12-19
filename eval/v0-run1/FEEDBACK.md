# eval/v0-run1 — Tern v0 피드백 (독립 평가자)

평가자는 설계 스레드와 분리된 세션이고, Tern은 `v0/SPEC.md`만 보고 배웠습니다. attempt1은 실행 없이 작성했고, 인터프리터 소스와 `private/`, `.out` 파일은 보지 않았습니다. 동결 후에는 인터프리터를 직접 돌려서 아래 함정들을 확인했습니다 (재현 스니펫은 각 항목에 있음).

## 결과 요약
- 첫 시도 통과: Tern 25/25, Python 25/25. 수정 라운드 0회.
- 토큰(주석 제외): Tern 3,747 / Python 4,321 → 문제당 150 vs 173 (Tern −13%).
- 스펙 고정비용 2,303 토큰을 포함하면 이 25문제에선 Tern 6,050 vs Python 4,321. 손익분기점은 한 컨텍스트에서 약 100개 풀이.
- Tern이 Python보다 길었던 문제: 07-rle (1.61×), 12-lis (1.09×). 둘 다 표준 라이브러리 부재 때문 (groupby, bisect).
- Tern이 가장 짧았던 문제: 08-transpose (0.49×), 03-fizzbuzz (0.56×), 11-anagram-groups (0.61×), 01 (0.65×). 입력 파싱(`IN.ints`)과 `print(list)`가 대부분의 이득.
- 실행 시간: 최대 Tern 0.66s, Python 0.49s (둘 다 17-dijkstra). 타임아웃(10s) 근처도 안 감.

## 1. 어렵거나 애매했던 점 (스펙 인용)
1. **괄호 없는 메서드 호출이 조용히 틀린 값이 됨.** "`x.f` with no parentheses means `f(x)` … Otherwise it is a normal method/attribute". `c.isalnum`(빌트인 아님)은 에러 없이 bound method 객체를 돌려주고, 그건 항상 참입니다. 04-palindromes에서 쓸 뻔했다가 스펙을 다시 읽고 피했습니다. `print(c.isalnum)` → `<built-in method isalnum ...>`. 빌트인 목록(isdigit, isalpha…)과 아닌 것(isalnum, isascii)의 경계를 외워야 하는 구조라 LLM에게 특히 위험합니다. **제안:** 괄호 없는 접근이 호출 가능한 메서드로 평가되면 컴파일/런타임 에러.
2. **사용자 함수 이름이 빌트인 UFCS를 전역으로 가로챔.** 20-components에서 union-find의 `find`를 정의하려다 빌트인 `find(s, sub)`와 겹친다는 걸 알고 `findset`으로 바꿨습니다. 실제로 `find(x) = x+1` 정의 후 `"abc".find("c")`는 TypeError. 빌트인이 ~100개라 `first`, `last`, `count`, `take`, `pop`, `split`, `find` 같은 흔한 이름과 충돌하기 쉽습니다. **제안:** 빌트인 이름 재정의 시 경고/에러, 또는 UFCS는 첫 인자 타입이 맞을 때만.
3. **`lines(s)`가 뒤쪽 빈 줄을 버림.** "`lines(s)` list of lines (trailing empty lines dropped)". 04, 09, 25는 "a line may be empty" 문제라 `lines`를 쓰면 마지막 빈 줄들이 사라져 인덱스 에러가 납니다. 저는 습관적으로 `IN.split("\n")`을 썼습니다. 가장 자연스러운 빌트인이 이 벤치의 흔한 입력 형식에서 함정입니다. **제안:** `lines`는 빈 줄 보존, 혹은 "첫 줄 N + N줄" 패턴용 빌트인.
4. **`sort(xs, f=nil, desc=false)`의 `f`가 key인지 comparator인지 스펙에 없음.** key로 가정했고 맞았습니다. comparator `(a, b) => a - b`를 넘기면 런타임 TypeError.
5. **`heap(xs=[])`가 주어진 리스트를 heapify하는지 불명확.** 19-toposort에서 그렇다고 가정했고 맞았습니다. 한 줄 명시가 필요합니다.
6. **dict 첫 키를 꺼낼 방법이 없음.** `next`가 키워드라 Python `next(iter(d))`를 못 씁니다 (syntax error). `first(d)`/`d.first`는 `KeyError: 0`. 23-lru에서 OrderedDict식 풀이를 못 하고 deque+타임스탬프 지연삭제로 우회했습니다. **제안:** `first`/`last`를 iterable 일반으로, 또는 `ordered dict`/LRU에 쓸 `popfirst(d)`.
7. **`del` 문이 없음** (`del d["a"]` → syntax error). 스펙에도 언급이 없습니다. 23-lru에서 `val.pop(key)`가 dict에도 통한다는 건 추측이었습니다(동작함). 스펙에 "삭제는 `d.pop(k)`"를 적어 주면 됩니다.
8. **중첩 컨테이너 print가 Python repr을 씀.** "nested containers print in bracket form" — 실제로 `print([[2,"b"]])` → `[2, 'b']`, 문자열에 따옴표가 붙습니다. 출력 문제에서 실수 유발 가능. 또 `print([""])`나 빈 원소는 공백만 남아 디버깅 시 보이지 않습니다.
9. **문자열 보간에 포맷 지정자가 없음** (`"{x:>5}"` → syntax error). `pad`가 있어서 이번엔 불필요했지만, 소수점 자리수 출력 문제가 나오면 막힐 것.
10. **문자열 안의 `{`는 항상 이스케이프 필요.** 09-balanced에서 `"([\{"`, `"\}"`를 써야 했습니다. 에러 메시지("unclosed { in string")는 명확해서 첫 실행에서 바로 고칠 수 있는 수준.

## 2. Tern으로 새어 들어간 Python 습관
- 이번 런에선 실제 실패로 이어진 건 없습니다. 위험했던 것: `xs.sort()`(제자리 정렬) — Tern은 컴파일 에러로 잡고 고칠 방법까지 알려 줍니다. 좋은 설계입니다.
- `c.isalnum` (1번 항목) — Python에선 괄호를 빠뜨리면 바로 눈에 띄지만 Tern에선 괄호 없는 호출이 정상 문법이라 실수가 숨습니다. 습관 충돌이 가장 큰 지점.
- 외부 변수 재바인딩: Python의 `nonlocal`/`global`이 없어서 22-expr-eval의 파서 위치를 `pos = [0]` 컨테이너로 우회했습니다. 스펙이 미리 알려 줘서 문제는 없었지만, 코드가 Python(`nonlocal pos`)보다 덜 자연스럽습니다.
- 한 줄 함수 본문에 할당 불가 (`inc() = x += 1` → syntax error). 직관적으로 기대할 만합니다.

## 3. 있었으면 한 것
- `runs(xs)` / groupby (07-rle: Python `groupby` 한 줄 vs Tern 수동 while 루프 8줄 → 1.61× 토큰).
- `bisect`/`lowerbound(xs, v)` (12-lis: 수동 이진탐색).
- 정규식 또는 `findall` (02-word-freq: 문자 단위 루프로 대체. 토큰은 비슷했지만 실수 여지가 큼).
- dict 첫 키 / ordered dict 연산 (23-lru).
- 포맷 지정자 (이번 벤치엔 불필요).

## 4. 쉬워진 곳 / 어려워진 곳
- 쉬워짐: 입력 파싱(`IN.ints`, `IN.words`), `print(list)`의 공백 구분 출력, `fill`/`grid`/`dd`/`group`/`tally`, `1..=n` 범위, `?:`, 마지막 식 반환. 08, 11, 16은 Python보다 확실히 짧고 읽기 쉬웠습니다.
- `memo`, `heap`, `deque`는 Python보다 import가 없어 편했습니다.
- 어려워짐: 07(groupby 부재), 12(bisect 부재), 23(dict 첫 키 부재). 그리고 "이 이름이 빌트인인가?"를 계속 확인해야 하는 인지 부담(1, 2번).

## 5. 신뢰도 ("테스트 없이 맞힐 자신")
- Python: 5/5
- Tern: 4/5. 결과적으론 다 맞았지만, 1·2·3번 함정을 스펙을 꼼꼼히 읽어서 피한 것이라 덜 조심스러운 작성자라면 몇 개는 틀렸을 겁니다.

## 6. 프로토콜 자체의 문제
1. **천장 효과.** 두 언어 모두 첫 시도 25/25라 정확도 비교가 불가능합니다. 정확도 차이를 보려면 함정이 많은 문제(빈 줄, 출력 형식, 큰 입력, 애매한 사양), 더 긴 다단계 문제, 또는 같은 문제를 여러 독립 세션/샘플로 반복 측정해 분산을 봐야 합니다.
2. **"생성 속도"를 재지 않음.** 사용자가 요청한 지표 중 하나인데 프로토콜엔 없습니다. 출력 토큰 수가 대리 지표일 뿐입니다. 실제 생성 시간이나 첫 통과까지의 총 토큰(수정 라운드 포함)을 기록하는 단계가 필요합니다.
3. **토크나이저가 legacy Claude BPE.** 현재 모델의 토큰 수와 다를 수 있습니다. 비율은 대체로 유지되겠지만 절대값 해석엔 주의.
4. **교차 언어 복사 통제가 약함.** 홀짝으로 작성 순서를 바꿔도 같은 컨텍스트에서 두 풀이를 연달아 쓰니 알고리즘은 사실상 공유됩니다. 언어별로 별도 세션을 두면 더 깨끗합니다.
5. **평가자가 설계자와 같은 모델 계열**이고 런이 1회입니다. 결과는 n=1 참고치로 봐야 합니다.
6. **"실행 전 자기 검토 수정"의 처리가 정의되지 않음.** 23-lru.tn에서 작성 직후(실행 전) 계획했다 빠뜨린 가드를 한 줄 추가했습니다 (log.md에 기록). 나중에 확인해 보니 그 가드 없이도 통과합니다.
7. **tools/runtests.py를 일부 읽음** (타임아웃 10s, 결과 비교 방식 확인용, 30–70행). 금지 목록엔 없지만 출력 정규화 방식을 알면 출력 형식에 덜 조심하게 되므로, 읽어도 되는지 명시하면 좋겠습니다.
8. **스펙 고정비용 처리.** metrics.py는 spec_tokens를 따로 보고하지만 "문제당 토큰 + 스펙/N" 같은 합산 지표가 없어 해석이 사람마다 달라질 수 있습니다.
