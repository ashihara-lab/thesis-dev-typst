#import "../template/chapter-preview.typ": chapter-preview
// Add imports above this line. Edit the manuscript inside chapter-body.
#let chapter-body = [
= 章のタイトル <chap-new>

== 背景と目的

研究の背景と章の目的を記述する．

== 方法

理論・実験・計算方法を記述する．

== 結果と考察

結果，解釈，限界を記述する．

== まとめ

この章の結論を記述する．
]

// Standalone entry point for Tinymist and Build chapter.
#chapter-preview(chapter-body)
