[English](README.md) | [한국어](README.ko.md) | [简体中文](README.zh-CN.md) | 日本語 | [Español](README.es.md) | [Português](README.pt-BR.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Русский](README.ru.md)

# Tern: LLM と AI コーディングエージェントのためのプログラミング言語

**Tern は、人間ではなく大規模言語モデル(LLM)や AI コーディングエージェントが書くことを前提に設計されたプログラミング言語です。** 中身は C を経由してネイティブコードにコンパイルされる Python 3 に、トークンを節約するいくつかの短縮記法を加えたものです。コンパイラは Tern 自身で書かれたセルフホスティング構成で、gcc だけで C シードからビルドでき、自分自身をバイト単位で完全に再現します。

出発点となった問いはこうです。人間がコードを一切読まないとしたら、モデルが正しいプログラムを最も速く、最も安く(出力トークンを最も少なく)、しかも一発で正しく書ける言語とはどのようなものか。Tern の各バージョン(v0 から v5)は、評価実行で計測された結果を受けてのみ変更されており、すべての実行記録がこのリポジトリに含まれています。

- **トークン効率:** 11 回の評価実行のうち 9 回で、Tern の解答は同じモデルが書いた Python の解答より 2% から 23% 短くなりました(「結果」を参照)。
- **Python 互換:** 評価者が書いた Python の解答 105 件のうち 104 件が、そのまま Tern として動作します。
- **ネイティブで高速:** Boehm GC ランタイムと GMP 多倍長整数を用いて C にコンパイルされます。再帰の深さ制限も整数の桁数制限もありません。
- **セルフホスティングコンパイラ:** `compiler/ternc.tn` は自分自身を C にコンパイルし、不動点に到達します(stage 2 == stage 3)。
- **プロンプトに収まる小さな仕様:** v5 の言語リファレンス全体(`v5/SPEC.md`)は約 1,800 トークンです。

## クイックスタート
gcc、libgc-dev、libgmp-dev、libpcre2-dev が必要です(Debian/Ubuntu: `apt install gcc libgc-dev libgmp-dev libpcre2-dev`)。
```
git clone https://github.com/yuchanahn/tern && cd tern
sh compiler/build.sh             # builds the compiler from its C seed (about 20 s)
sh v5/tern prog.tn < input.txt   # compile (cached) and run
```
Tern で書いた単語頻度カウントのプログラムです(50 トークン。同じプログラムを慣用的な Python で書くと 66 トークン):
```
words = IN.lower().findall(r'[a-z]+')
for w, c in words.tally.items().sort(key=p => (-p[1], p[0])): print(w, c)
```
`IN` は標準入力全体、`x.f` は括弧の要らないドット呼び出し、`tally` は要素の出現数を数える機能、`p => ...` はラムダです。普通の Python もそのまま動きます。モデルに Tern を教えるには、`v5/SPEC.md` をコンテキストに入れてください。

## 結果
1 つの高性能なモデルが、言語設計に使っていないホールドアウトの問題セットに対して、Tern と Python の両方で解答を書きました。トークン数はレガシーの Claude BPE トークナイザーで数え、コメントと空行は除いています。「損益分岐点」とは、短い解答で浮いたトークンが仕様のトークン分を取り戻すまでに、1 つのコンテキストに何問入れる必要があるかを示します。生データ: `eval/<run>/metrics.md`、`metrics.json`、`FEEDBACK.md`。

| 実行 | 問題数 | 一発正解 (Tern / Python) | トークン Tern / Python | 比率 | 仕様トークン | 損益分岐点 |
|---|---|---|---|---|---|---|
| v0-run1 (bench) | 25 | 25 / 25 | 3,747 / 4,321 | 0.87 | 2,303 | 100 |
| v1-run1 (bench) | 25 | 24 / 25 | 3,359 / 4,160 | 0.81 | 1,490 | 47 |
| v1-run1 (bench2) | 15 | 14 / 14 | 2,595 / 2,953 | 0.88 | 1,490 | 62 |
| v2-run1-b2 | 15 | 15 / 15 | 2,631 / 2,961 | 0.89 | 1,520 | 69 |
| v2-run1-b3 | 10 | 10 / 10 | 4,933 / 4,916 | 1.00 | 1,520 | 該当なし |
| v3-run1-b3 | 10 | 10 / 10 | 4,141 / 4,759 | 0.87 | 1,807 | 29 |
| v3-run1-b4 | 10 | 9 / 9 | 5,708 / 6,893 | 0.83 | 1,807 | 15 |
| v4-run1-b4 | 10 | 9 / 9 | 5,614 / 6,572 | 0.85 | 1,692 | 18 |
| v4-run1-b5 | 10 | 10 / 10 | 8,917 / 11,561 | 0.77 | 1,692 | 6 |
| v5-run1-b4 | 10 | 9 / 9 | 6,791 / 6,572 | 1.03 | 1,781 | 該当なし |
| v5-run1-b5 | 10 | 10 / 10 | 11,378 / 11,561 | 0.98 | 1,781 | 97 |

現時点でわかっていること:
- 一発正解率はすべての実行で同じでした。1 つの高性能なモデルを使い、両言語とも Python 相当のセマンティクスを持つ条件では、問題セットによって両者の差は現れませんでした(実際の正解率の差をどう計測するかは `CHANGES.md` で論じています)。
- Tern は 11 回中 9 回の実行で短くなり、その差は最大 23% でした。v5 は素の Python に近づき(クラス、データクラス、`Fraction`、f 文字列のみ)、v5 の評価者もほぼ Python 的に書いたため、v5 の解答は Python の解答とほぼ同じ長さになっています。
- v4 の土台となった調査(`research/`)によれば、実際の BPE トークナイザーのもとでは表層の構文はすでにトークン数の下限近くにあります。1 スペースのインデント、より短いキーワード、暗黙の `it` ラムダは、いずれも削減効果が 1% 未満でした。本当に効くのは、一発正解率、仕様のサイズ、ライブラリのカバー範囲です。

## よくある質問
**普通に Python を使えばよいのでは?** Tern はほとんど Python そのものであり、それは意図的です。モデルは自分がすでに「考えている」言語でコードを書くからです。Tern は、モデルが確信を持てる箇所でトークンを節約する短縮記法を加え、モデルがつまずきやすい Python の制限(再帰の深さ制限、int から str への変換の桁数制限)を取り除き、ネイティブコードにコンパイルします。

**Tern は人間向けの言語ですか?** いいえ。LLM がどれだけ速く、安く、正確に書けるかに最適化されています。人間が読むのはもちろん歓迎ですが、可読性は目標ではありません。

**どのくらい速いのですか?** v5 の bench5 実行では、コンパイルされた Tern は 10 問中 9 問で CPython より高速でした。合計時間(各問題で最も遅いテストの合計で 1.98 s 対 1.64 s)は、両者の解答が異なるアルゴリズムを使った 1 問に大きく左右されています。`eval/v5-run1-b5/FEEDBACK.md` と `CHANGES.md` を参照してください。

**Python から欠けている機能は?** `with`、`async`、`match`、`*args`/`**kw` 引数、`decimal`、そしてイテレータオブジェクト(`__next__`、`iter()`)です。ジェネレータは即時評価され、リストを返します。

**モデルに Tern をどう渡せばよいですか?** `v5/SPEC.md` をプロンプトまたはシステムプロンプトに貼り付け、Tern で書くよう依頼してください。評価実行を具体的にどう行ったかは `EVAL_PROTOCOL.md` に記載しています。

**自分の実験に使ってもよいですか?** はい、MIT ライセンスのもとでご利用いただけます。結果を公表する場合、引用情報は `CITATION.cff` にあります。

## リポジトリ構成
- `vN/SPEC.md` — バージョン N の言語リファレンス(単体で完結しており、モデルが Tern を学ぶための資料)。最新版: `v5/`
- `v2/tern` … `v5/tern` — ランナー(v2–v4 は旧来の文字列補間ルールである `TERN_COMPAT=4` で実行)(ネイティブコンパイラは `compiler/`);`v0/`、`v1/` の `tern.py` — 旧 Python インタープリタ。参考として残しています
- `CHANGES.md` — バージョン間の変更点とその理由
- `bench/problems/<key>/` — v0 セット: 25 課題(易 01–08、中 09–16、難 17–25)、`problem.md` + `tests/`
- `bench2/problems/<key>/` — ホールドアウトセット: より難しい 15 課題
- `bench3/problems/<key>/` — ホールドアウトセット: 言語そのものがリスクとなる 10 課題(エスケープ、波括弧、例外を使わないパース、日付、ラップアラウンド算術、大量の整形出力)
- `bench4/problems/<key>/` — ホールドアウトセット: エッジケースと大きな入力を含む、長くてルールの多い 10 課題(金額、電卓、行揃え、部屋、燃料、キャッシュ、diff、VM、厳密な線形代数、設定ファイル)
- `bench5/problems/<key>/` — ホールドアウトセット: 状態を持つシミュレーション、ミニインタープリタ、パーサー、十進演算、日付の繰り返しなど 10 課題
- `research/` — v4 の土台となったトークン寄与分析と記法書き換えの計測
- `tools/runtests.py` — 解答ディレクトリをテストに対して実行
- `tools/metrics.py` — トークン数(レガシーの Claude BPE トークナイザー、`tools/tok.py`)、合格率、試行回数
- `EVAL_PROTOCOL.md` — 評価者が計測を行う手順
- `eval/<run>/` — 計測の実行記録
- `private/` — 参照解答とテスト生成器。ベンチマークが汚染されないよう、公開リポジトリには含めていません

プログラムの実行
```
sh compiler/build.sh                   # once per machine: builds the compiler from its C seed (~20 s, needs gcc, libgc, libgmp, libpcre2)
sh v5/tern prog.tn < input.txt         # compile (cached) and run
python3 v1/tern.py prog.tn < input.txt # the old v1 interpreter
```
テストの実行
```
python3 tools/runtests.py [--set bench|bench2|bench3|bench4|bench5] --lang tern --dir SOLDIR [keys...]   # uses the newest version's runner
python3 tools/runtests.py [--set bench|bench2|bench3|bench4|bench5] --lang py   --dir SOLDIR [keys...]
```
トークンカウンター: `python3 tools/tok.py file...`(`tokenizers` 0.21.4 が必要です。`pip install tokenizers==0.21.4` でインストールするか、`tools/vendor/` に置いてください)。

## ネイティブコンパイラ
Tern で書かれた、C ランタイムを用いるコンパイラです。gcc だけで C シードから自分自身をビルドし、自分自身を正確に再現します。`compiler/README.md` を参照してください。

## コントリビュート
どなたでも参加を歓迎します。特に役立つ貢献は次のとおりです:
- Issue: コンパイラやランタイムのバグ、`v5/SPEC.md` のわかりにくい箇所、動くはずなのに動かないプログラム
- プルリクエスト: 修正、より高速なランタイムコード、より良いエラーメッセージ、テストの追加
- 新しいベンチマーク問題(`problem.md` と `tests/NN.in` / `tests/NN.out`)
- 言語のアイデア: モデルが一発で正しく書きやすくなるよう Tern をどう改善できるか

始め方は `CONTRIBUTING.md` を参照してください。

## 支援
Tern が役に立ったら、[GitHub Sponsors](https://github.com/sponsors/yuchanahn) から開発を支援していただけます。暗号資産での寄付も受け付けています。

- 暗号資産 (EVM: Ethereum, Polygon, Arbitrum, Base, BNB Chain): `0x2988Fbf745164e5b805AfF37d7aeF22c711409Ca`

## ライセンス
MIT。`LICENSE` を参照してください。
