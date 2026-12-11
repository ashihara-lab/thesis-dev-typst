#import "../template/physics.typ": deriv, partial-deriv, commutator, vector

= 組版の例

== 数式と相互参照

$ i ℏ (dif rho)/(dif t) = [H, rho] $ <eq-evolution>

式 @eq-evolution は密度演算子の時間発展を記述する．
微分を定義済みの関数で記述する場合は $ deriv(rho, t) $ と書ける．

== 図と表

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
