#import "../src/template/style.typ": thesis-style, title-page, front-matter, main-matter, chapter-format
#let info = (title: [Layout regression], english-title: [Layout regression], author: "Test", degree: [Test], institution: [Institute], department: [Department], date: [Date])
#show: thesis-style.with(info)
#set text(lang: "en")
#set page(numbering: none)
#title-page(info)
#front-matter[
  Front marker one.
  #pagebreak()
  Front marker two.
]
#main-matter[
  = FIRSTCHAPTER <chap-first>
  Main marker one.
  $ x = 1 $ <eq-first>
  #figure(rect(width: 15mm, height: 10mm), kind: image, caption: [First plot]) <fig-first>
  #figure(table(columns: 1, [Cell]), caption: [First table]) <tab-first>
  #pagebreak()
  Main marker two.
  #pagebreak()
  == SECTIONHEADER
  Main marker three.
  = SECONDCHAPTER <chap-second>
  Main marker four.
  $ x = 2 $ <eq-second>
  #figure(rect(width: 15mm, height: 10mm), kind: image, caption: [Second plot]) <fig-second>
  #figure(table(columns: 1, [Cell]), caption: [Second table]) <tab-second>

  First equation: @eq-first.

  Second equation: @eq-second.

  First figure: @fig-first.

  Second figure: @fig-second.

  First table: @tab-first.

  Second table: @tab-second.

  #pagebreak(weak: true)
  #counter(heading).update(0)
  #chapter-format.update("A")
  #set heading(numbering: "A.1")
  = APPENDIXCHAPTER
  $ x = 3 $ <eq-appendix>

  Appendix equation: @eq-appendix.

  Original equation: @eq-first.
]
