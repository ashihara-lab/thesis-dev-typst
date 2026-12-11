#import "../template/chapter-preview.typ": chapter-preview
// Add imports above this line. Edit the manuscript inside chapter-body.
#let chapter-body = [
= 理論 <chap-theory>

研究の原理や理論を記述する．

$ i ℏ (dif rho)/(dif t) = [H, rho] $ <eq-theory>

@eq-theory は密度演算子の時間発展を表す．
]

// Standalone entry point for Tinymist and Build chapter.
#chapter-preview(chapter-body)
