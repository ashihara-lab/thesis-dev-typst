#let chapter-format = state("chapter-format", "1")
#let chapter-number(n, equation: false) = {
  let chapter = counter(heading).get().first()
  let pattern = chapter-format.get() + ".1"
  numbering(if equation { "(" + pattern + ")" } else { pattern }, chapter, n)
}

#let thesis-style(info, body) = {
  set document(title: info.title, author: info.author, date: none)
  set page(paper: "a4", margin: (left: 32mm, right: 25mm, top: 25mm, bottom: 25mm), numbering: "1")
  set text(font: ("Libertinus Serif", "Noto Serif CJK JP"), lang: "ja", size: 11pt)
  set par(justify: true, leading: 0.65em, spacing: 0.8em, first-line-indent: 1em)
  set heading(numbering: "1.1")
  show heading: set text(font: "Noto Sans CJK JP", weight: "bold", fill: rgb("#303030"))
  set math.equation(numbering: n => chapter-number(n, equation: true))
  set figure(numbering: n => chapter-number(n))
  show heading.where(level: 1): it => {
    if it.numbering != none {
      pagebreak(weak: true)
      counter(math.equation).update(0)
      counter(figure.where(kind: image)).update(0)
      counter(figure.where(kind: table)).update(0)
      counter(figure.where(kind: raw)).update(0)
    }
    it
  }
  body
}

#let title-page(info) = {
  align(center)[
    #v(12mm)
    #text(size: 27pt, info.degree)
    #v(25mm)
    #text(size: 24pt, info.title)
    #v(12mm)
    #text(size: 16pt, info.english-title)
    #v(36mm)
    #text(size: 20pt, info.author)
    #v(15mm)
    #info.institution #linebreak()
    #info.department #linebreak()
    #info.date
  ]
}
