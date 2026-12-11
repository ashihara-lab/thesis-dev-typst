#set document(date: none)
#set text(font: "Libertinus Serif", lang: "en", size: 11pt)
#set page(paper: "a4", margin: 20mm)

First @zeta2024.

Second @alpha2020.

Third @beta2021.

Fourth @gamma2022.

Cluster @zeta2024 @alpha2020 @beta2021.

Separated @zeta2024 @gamma2022.

Locator @alpha2020[p. 7].

#bibliography("fixtures/bibliography.bib", style: "../src/template/thesis-numeric.csl", title: [Reference fixture])
