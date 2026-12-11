// Standalone review entry point. The selected chapter is passed by the CLI.
// All counters and citations are local to this document.
#import "metadata.typ": thesis-info
#import "template/style.typ": thesis-style, main-matter
#show: thesis-style.with(thesis-info)
#let chapter-path = sys.inputs.at("chapter")
#main-matter[
  #include chapter-path
  #bibliography("references/references.bib", title: [参考文献], style: "template/thesis-numeric.csl")
]
