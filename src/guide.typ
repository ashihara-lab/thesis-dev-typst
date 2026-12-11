#import "template/style.typ": thesis-style, title-page, front-matter, main-matter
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
#set page(numbering: none)
#title-page(guide-info)
#front-matter[
  #outline(title: [目次], depth: 3)
]
#main-matter[
#include "guide/01-start.typ"
#include "guide/02-examples.typ"
#include "guide/03-science.typ"
#include "guide/04-references.typ"
#include "guide/05-workflow.typ"
#include "guide/06-style.typ"
#include "guide/07-troubleshooting.typ"
#pagebreak(weak: true)
#bibliography("guide/examples.bib", title: [参考文献], style: "template/thesis-numeric.csl")
]
