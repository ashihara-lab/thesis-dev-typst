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
#set page(numbering: none)
#title-page(guide-info)
#set page(numbering: "i")
#counter(page).update(1)
#outline(title: [目次], depth: 3)
#set page(numbering: "1")
#counter(page).update(1)
#include "guide/01-start.typ"
#include "guide/02-examples.typ"
#bibliography("guide/examples.bib", title: [参考文献], style: "ieee")
