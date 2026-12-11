#import "template/style.typ": thesis-style, title-page
#let guide-info = (
  title: [Typst 学位論文執筆ガイド],
  english-title: [Thesis Writing Guide],
  author: "芦原研究室",
  degree: [使用ガイド],
  institution: [東京大学大学院工学系研究科],
  department: [物理工学専攻],
  date: [開発版],
)
#show: thesis-style.with(guide-info)
#title-page(guide-info)
#outline(title: [目次])
#pagebreak()
#include "guide/01-start.typ"
#include "guide/02-examples.typ"
#bibliography("guide/examples.bib", title: [参考文献], style: "ieee")
