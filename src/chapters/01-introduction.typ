#import "../template/chapter-preview.typ": chapter-preview
// Add imports above this line. Edit the manuscript inside chapter-body.
#let chapter-body = [
= 序論

ここに研究背景，目的，論文の構成を記述する．
引用の記法は @einstein1905 のように記述する．
]

// Standalone entry point for Tinymist and Build chapter.
#chapter-preview(chapter-body)
