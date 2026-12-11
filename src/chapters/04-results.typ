#import "../template/chapter-preview.typ": chapter-preview
#import "../template/figures.typ": panel, panel-figure, scientific-table
#import "../template/physics.typ": quantity
// Edit the manuscript inside chapter-body. Replace all example content.
#let chapter-body = [
= 結果と考察 <chap-results>

== 吸収線形状

@fig-spectrum に合成吸収スペクトルとモデルからの偏差を示す．波数 $x$ に対して中心2350 cm#super[−1]，半値半幅3 cm#super[−1]，ピーク光学的厚さ0.12のローレンツ関数を計算した．合成点には振幅0.002の決定的な正弦摂動を加えた．モデル曲線は設定値によるものであり，フィット結果ではない．

#panel-figure((
  panel(image("../figures/synthetic-spectrum.svg", width: 100%), caption: [合成点とモデル曲線]),
  panel(image("../figures/synthetic-residual.svg", width: 100%), caption: [合成点とモデルの差]),
), caption: [説明用の合成データ．横軸は中心からの波数差（cm#super[−1]），縦軸は (a) 光学的厚さ，(b) 光学的厚さの差．横軸の目盛は −12，−6，0，6，12，縦軸の目盛は (a) 0，0.06，0.12，(b) −0.003，0，0.003．青線は設定モデル，橙点は合成点を表す．]) <fig-spectrum>

== 定量的評価

#figure(scientific-table(
  ([パラメータ], [設定値], [単位]),
  (([中心波数], [2350], [cm#super[−1]]),
   ([半値全幅], [6.0], [cm#super[−1]]),
   ([ピーク光学的厚さ], [0.120], [—])),
), caption: [合成モデルに与えたパラメータ．推定値ではない．]) <tab-parameters>

@tab-parameters の値は合成データの生成条件である．実際の解析では推定値，不確かさ，推定方法を区別して報告する．表記例として #quantity("6.0", [cm#super[−1]], uncertainty: "0.2") のように値と単位をまとめられる（この不確かさは書式例であり，推定していない）．

== 考察と限界

実測データでは残差の系統性，分解能，ベースライン，モデル間の識別可能性を検討する．ここでは既知モデルから生成した値を示すだけであり，物理機構の実験的検証やパラメータ推定の妥当性を主張しない．
]

#chapter-preview(chapter-body)
