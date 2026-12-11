#import "../template/chapter-preview.typ": chapter-preview
#import "../template/figures.typ": scientific-table
// Edit the manuscript inside chapter-body. Replace all example content.
#let chapter-body = [
= 実験方法 <chap-experiment>

== 光学配置

@fig-optics に透過吸収測定を想定した光学配置を示す．光源からの光を分岐し，参照強度と試料透過強度を取得する．図は概念図であり，実際の装置図ではない．

#figure(image("../figures/absorption-optics.svg", width: 85%), caption: [透過吸収測定の模式図．左から光源，分岐素子，試料セル，検出器を示す．下側は参照光路である．]) <fig-optics>

== 測定条件

#figure(scientific-table(
  ([項目], [設定値], [単位]),
  (([中心波数], [2350], [cm#super[−1]]),
   ([波数間隔], [1.0], [cm#super[−1]]),
   ([光路長], [1.0], [mm]),
   ([温度], [295], [K])),
), caption: [説明用の仮想測定条件．実測値ではない．]) <tab-conditions>

@tab-conditions のように，測定の再現に必要な条件を整理する．実際の論文では光源・検出器の仕様，試料純度，圧力，校正方法，積算回数も記載する．

== データ処理

参照信号と透過信号を対応付け，自然対数を用いて光学的厚さを求める．暗信号，ベースライン，分解能，雑音の影響を検討する．本見本では実測信号を使用せず，理論曲線と決定的な微小摂動から合成データを構成する．
]

#chapter-preview(chapter-body)
