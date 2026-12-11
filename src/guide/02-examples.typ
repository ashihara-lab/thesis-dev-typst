#import "../template/physics.typ": deriv, partial-deriv, commutator, vector

= 組版の例

== 基本的な記述

通常の文章はそのまま入力する．空行で段落を区切り，見出しの階層は等号の個数で指定する．文書のスタイル設定は本文中に繰り返さない．

```typ
= 章タイトル
== 節タイトル
=== 項タイトル

通常の段落．*強調* と _斜体_ を使用する．

- 箇条書きの項目
- 次の項目

+ 番号付き項目
+ 次の項目
```

通常の段落．*強調* と _斜体_ を使用する．

- 箇条書きの項目
- 次の項目

+ 番号付き項目
+ 次の項目

脚注は `#footnote[補足説明]` で挿入できる．脚注の例#footnote[本文の補足説明をここに記述する．]．文献とは区別する．

== 数式と相互参照

```typ
$ i ℏ (dif rho)/(dif t) = [H, rho] $ <eq-evolution>
@eq-evolution を参照する．
```

行内数式は `$E = h nu#import "../template/physics.typ": deriv, partial-deriv, commutator, vector

= 組版の例

 のように記述する．例：$E = h nu$．別行数式はドル記号の内側に空白を置く．ラベルは文書全体で一意にする．番号の手入力は避ける．


$ i ℏ (dif rho)/(dif t) = [H, rho] $ <eq-evolution>

式 @eq-evolution は密度演算子の時間発展を記述する．
微分を定義済みの関数で記述する場合は $ deriv(rho, t) $ と書ける．

== 図と表

```typ
#figure(
  image("../figures/example.svg", width: 80%),
  caption: [図の説明],
) <fig-example>
@fig-example に示す．
```

画像パスは記述したソースファイルからの相対パスである．この例は chapters 内のファイルを想定している．実際の画像は自分で用意する．


#figure(
  rect(width: 60mm, height: 18mm, stroke: 0.7pt, fill: rgb("#eeeeee")),
  kind: image,
  caption: [図の例],
) <fig-sample>

@fig-sample に図の例を示す．

#figure(
  table(columns: 2, stroke: none, table.hline(), [量], [値], table.hline(), [波長], [4.5 µm], [時間幅], [100 fs], table.hline()),
  caption: [測定条件の例],
) <tab-sample>

@tab-sample は表の例である．

== 文献

文献を引用する例：@einstein1905．
