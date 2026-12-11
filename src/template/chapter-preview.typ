// Shared entry-point styling for a chapter compiled independently.
#import "../metadata.typ": thesis-info
#import "style.typ": thesis-style, main-matter

#let chapter-preview(body) = {
  show: thesis-style.with(thesis-info)
  main-matter[
    #body
    #bibliography("../references/references.bib", title: [参考文献], style: "thesis-numeric.csl")
  ]
}
