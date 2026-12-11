// Group related panels into a single numbered figure. A panel gets an explicit
// alphabetical suffix; cross-reference the parent figure plus the suffix.
#let panel(body, caption: none) = (body: body, caption: caption)
#let panel-figure(panels, caption: none, columns: 2) = {
  assert(type(columns) == int and columns > 0, message: "columns must be a positive integer.")
  assert(panels.len() > 0, message: "At least one panel is required.")
  let cells = panels.enumerate().map(((i, p)) => align(center)[
    #p.body
    #linebreak()
    #text(size: 9pt)[#numbering("(a)", i + 1) #if p.caption != none { p.caption }]
  ])
  figure(
    grid(columns: (1fr,) * columns, gutter: 12pt, ..cells),
    kind: image,
    caption: caption,
  )
}

// Publication-style table with horizontal rules and right-aligned numeric cells.
// Caller supplies headers, content and units explicitly.
#let scientific-table(headers, rows, alignments: none) = {
  let n = headers.len()
  assert(n > 0, message: "A table requires at least one column.")
  for row in rows {
    assert.eq(row.len(), n, message: "All rows must match the number of headers.")
  }
  let alignment = if alignments == none { (left,) + (right,) * (n - 1) } else { alignments }
  assert.eq(alignment.len(), n)
  table(
    columns: n,
    align: alignment,
    stroke: none,
    inset: 6pt,
    table.hline(stroke: 0.9pt),
    table.header(..headers),
    table.hline(stroke: 0.5pt),
    ..rows.flatten(),
    table.hline(stroke: 0.9pt),
  )
}
