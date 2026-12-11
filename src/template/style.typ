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
  show heading.where(level: 1): set text(size: 19pt)
  show heading.where(level: 2): set text(size: 14pt)
  show heading.where(level: 3): set text(size: 12pt)
  show figure.caption: set text(size: 10pt)
  show figure.caption: set par(first-line-indent: 0pt)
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


// Running header: use the physical page to find its chapter and section.
// Suppress the header on chapter-opening pages; page numbers stay in the footer.
#let running-header = context {
  let physical = here().page()
  let chapters = query(heading.where(level: 1)).filter(h => h.location().page() <= physical)
  if chapters.len() > 0 {
    let chapter = chapters.last()
    if chapter.location().page() < physical {
      let sections = query(heading.where(level: 2)).filter(h =>
        h.location().page() <= physical and h.location().page() >= chapter.location().page()
      )
      let current = if calc.odd(counter(page).get().first()) and sections.len() > 0 {
        sections.last()
      } else {
        chapter
      }
      set text(font: "Noto Sans CJK JP", size: 8pt, fill: rgb("#5f6368"))
      align(if calc.odd(counter(page).get().first()) { right } else { left }, current.body)
      line(length: 100%, stroke: 0.4pt + rgb("#b0b0b0"))
    }
  }
}

// The cover, front matter, and main matter share these transitions.
#let front-matter(body) = {
  set page(numbering: "i", header: none)
  counter(page).update(1)
  body
}

#let main-matter(body) = {
  set page(numbering: "1", header: running-header)
  counter(page).update(1)
  body
}
