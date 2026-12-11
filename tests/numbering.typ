#import "../src/template/style.typ": thesis-style, chapter-format
#let info = (title: [Numbering regression], author: "Test")
#show: thesis-style.with(info)
= First <chapter-one>
$ x = 1 $ <eq-one>
$ x = 2 $ <eq-two>
#figure(rect(width: 10mm, height: 10mm), kind: image, caption: [First figure]) <fig-one>
#figure(table(columns: 1, [Cell]), caption: [First table]) <table-one>

= Second <chapter-two>
$ x = 3 $ <eq-three>
#figure(rect(width: 10mm, height: 10mm), kind: image, caption: [Second figure]) <fig-two>
#figure(table(columns: 1, [Cell]), caption: [Second table]) <table-two>

References across chapters: @eq-one, @eq-two, @eq-three, @fig-one, @fig-two, @table-one, @table-two.

#pagebreak(weak: true)
#counter(heading).update(0)
#chapter-format.update("A")
#set heading(numbering: "A.1")
= Appendix <appendix-one>
$ x = 4 $ <eq-four>
Reference: @eq-four.

#context {
  assert.eq(counter(heading).at(<chapter-one>), (1,))
  assert.eq(counter(heading).at(<chapter-two>), (2,))
  assert.eq(counter(math.equation).at(<eq-one>), (1,))
  assert.eq(counter(math.equation).at(<eq-two>), (2,))
  assert.eq(counter(math.equation).at(<eq-three>), (1,))
  assert.eq(counter(figure.where(kind: image)).at(<fig-one>), (1,))
  assert.eq(counter(figure.where(kind: image)).at(<fig-two>), (1,))
  assert.eq(counter(figure.where(kind: table)).at(<table-one>), (1,))
  assert.eq(counter(figure.where(kind: table)).at(<table-two>), (1,))
  assert.eq(counter(heading).at(<appendix-one>), (1,))
  assert.eq(counter(math.equation).at(<eq-four>), (1,))
  assert.eq(state("chapter-format", "1").at(<eq-four>), "A")
  [Counter regression assertions passed.]
}
