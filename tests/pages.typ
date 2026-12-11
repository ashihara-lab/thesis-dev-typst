#import "../src/template/style.typ": thesis-style, title-page, front-matter, main-matter
#let info = (title: [Page test], english-title: [Page test], author: "Test", degree: [Test], institution: [Institute], department: [Department], date: [Date])
#show: thesis-style.with(info)
#set page(numbering: none)
#title-page(info)
#front-matter[
  #metadata("front") <front-first>
  Front matter.
  #pagebreak()
  #metadata("front2") <front-second>
  Second front matter page.
]
#main-matter[
  = Chapter <chapter-start>
  First chapter.
  #metadata("main") <main-first>
  #pagebreak()
  #metadata("main2") <main-second>
  Second main page.
]
#context {
  assert.eq(locate(<front-first>).page(), 2)
  assert.eq(counter(page).at(<front-first>), (1,))
  assert.eq(counter(page).at(<front-second>), (2,))
  assert.eq(locate(<main-first>).page(), 4)
  assert.eq(counter(page).at(<main-first>), (1,))
  assert.eq(counter(page).at(<main-second>), (2,))
  [Page transition assertions passed.]
}
