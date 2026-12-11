// degree-type: "master" or "doctor"
#let degree-type = "doctor"
#let degree-name(kind) = {
  assert(kind in ("master", "doctor"), message: "degree-type must be master or doctor")
  if kind == "master" { [修士論文] } else { [博士論文] }
}
#let thesis-info = (
  title: [論文タイトル],
  english-title: [Thesis Title],
  author: "著者名",
  degree: degree-name(degree-type),
  institution: [東京大学大学院工学系研究科],
  department: [物理工学専攻],
  date: [20XX年XX月],
)


// 製本所の実測・指定寸法に合わせること．既定値は例示にすぎない．
#let binding-info = (
  trim-height: 297mm,
  trim-width: 210mm,
  spine-width: 12mm,
  bleed: 0mm,
  spine-rotation: 90deg,
)
