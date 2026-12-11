#import "metadata.typ": thesis-info
#import "template/style.typ": thesis-style, title-page, chapter-format, front-matter, main-matter
#show: thesis-style.with(thesis-info)

#set page(numbering: none)
#title-page(thesis-info)

#front-matter[
  #include "frontmatter/abstract.typ"
  #pagebreak(weak: true)
  #outline(title: [目次], depth: 3)
]

#main-matter[
  #include "chapters/01-introduction.typ"
  #include "chapters/02-theory.typ"

  #pagebreak(weak: true)
  #include "backmatter/acknowledgements.typ"
  #pagebreak(weak: true)
  #bibliography("references/references.bib", title: [参考文献], style: "template/thesis-numeric.csl")

  #pagebreak(weak: true)
  #counter(heading).update(0)
  #chapter-format.update("A")
  #set heading(numbering: "A.1")
  #include "backmatter/appendix.typ"
]
