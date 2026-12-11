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
  #import "chapters/01-introduction.typ": chapter-body as introduction
  #introduction
  #import "chapters/02-theory.typ": chapter-body as theory
  #theory
  #import "chapters/03-experiment.typ": chapter-body as experiment
  #experiment
  #import "chapters/04-results.typ": chapter-body as results
  #results
  #import "chapters/05-conclusion.typ": chapter-body as conclusion
  #conclusion

  #pagebreak(weak: true)
  #include "backmatter/acknowledgements.typ"
  #pagebreak(weak: true)
  #bibliography("references/references.bib", title: [参考文献], style: "template/thesis-numeric.csl")

  #pagebreak(weak: true)
  #counter(heading).update(0)
  #chapter-format.update("A")
  #set heading(numbering: "A.1")
  #include "backmatter/appendix.typ"
  #include "backmatter/appendix-b.typ"
]
