#import "../metadata.typ": thesis-info, binding-info

#assert(binding-info.spine-width > 0mm)
#assert(binding-info.bleed >= 0mm)
#set document(title: thesis-info.title, author: thesis-info.author, date: none)
#set page(
  width: binding-info.spine-width + 2 * binding-info.bleed,
  height: binding-info.trim-height + 2 * binding-info.bleed,
  margin: 0pt,
  numbering: none,
)
#set text(font: ("Libertinus Serif", "Noto Serif CJK JP"), lang: "ja", size: 9pt)
#let spine-content = block(width: binding-info.trim-height - 20mm, inset: 1mm)[
  #align(center)[
    #thesis-info.title
    #linebreak()
    #thesis-info.english-title #h(1em) #thesis-info.author
  ]
]
#context {
  let dimensions = measure(spine-content)
  assert(dimensions.height <= binding-info.spine-width, message: "Spine title too tall: increase spine width or adjust typography.")
  align(center + horizon, rotate(binding-info.spine-rotation, reflow: true, spine-content))
}
