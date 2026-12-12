#import "../template/chapter-preview.typ": chapter-preview
// Edit the manuscript inside chapter-body. Replace all example content.
#let chapter-body = [
= 結論 <chap-conclusion>

== まとめ

本見本では吸収分光法を題材として，背景，理論，方法，結果，考察を一貫して記述する構成を示した．実際の論文では，序論で提示した目的に対し，何が明らかになったかを根拠とともに記述する．合成データの説明は実際の研究成果に置き換える．

== 今後の課題

モデルの適用範囲，測定の制約，残る不確実性を整理し，それらを解決するために必要な実験・計算を具体的に示す．
]

#chapter-preview(chapter-body)
