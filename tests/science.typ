#import "../src/template/style.typ": thesis-style
#import "../src/template/physics.typ": *
#import "../src/template/figures.typ": panel, panel-figure, scientific-table
#show: thesis-style.with((title: [Science test], author: "Test"))

= Physics

$ ket(psi) = sum_n c_n ket(n) $
$ bra(psi) ket(psi) = braket(psi, psi) = 1 $
$ matrix-element(e, H, g) $
$ i ℏ deriv(rho, t) = commutator(H, rho) $
$ real-part(z) + i imag-part(z) $
$ nabla dot vector(D) &= rho, \
  nabla times vector(H) &= vector(J) + partial-deriv(vector(D), t) $ <eq-field>

#quantity("4.50", "µm", uncertainty: "0.05")
#quantity(scientific("1.20", 9), "V/m")
#quantity("2350", [cm#super[−1]])
#molecule(("C", 1), ("O", 2))
#molecule(("N", 1), ("H", 4), charge: [+])

#panel-figure((
  panel(image("../src/guide/assets/optics-demo.svg", width: 100%), caption: [SVG]),
  panel(image("../build/vector-fixture.pdf", width: 100%), caption: [PDF]),
), caption: [Vector image regression]) <fig-vector>

#figure(scientific-table(
  ([Quantity], [Value]),
  (([Energy], [1.20]), ([Time], [100])),
), caption: [Scientific table]) <tab-science>

@eq-field, @fig-vector, @tab-science

#context {
  assert.eq(counter(figure.where(kind: image)).at(<fig-vector>), (1,))
  assert.eq(counter(figure.where(kind: table)).at(<tab-science>), (1,))
  assert(query(<fig-vector>).first().kind == image)
  [Scientific-writing smoke test passed.]
}
