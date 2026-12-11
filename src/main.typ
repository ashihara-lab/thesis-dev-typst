#import "metadata.typ": thesis-info
#import "template/style.typ": thesis-style, title-page
#show: thesis-style.with(thesis-info)

#title-page(thesis-info)
#outline(title: [目次])
#pagebreak()
#include "chapters/01-introduction.typ"
#bibliography("references/references.bib", title: [参考文献], style: "ieee")
