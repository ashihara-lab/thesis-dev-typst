#let deriv(f, x) = $ (dif #f)/(dif #x) $
#let partial-deriv(f, x) = $ (partial #f)/(partial #x) $
#let commutator(a, b) = $ [#a, #b] $
#let vector(x) = math.bold(x)

// Explicit mathematical conventions. No implicit unit conversion or rounding.
#let bra(x) = $lr(\u{27e8} #x \u{007c})$
#let ket(x) = $lr(\u{007c} #x \u{27e9})$
#let braket(x, y) = $lr(\u{27e8} #x \u{007c} #y \u{27e9})$
#let matrixelement(x, op, y) = $lr(\u{27e8} #x \u{007c} #op \u{007c} #y \u{27e9})$
#let realpart = math.op("Re")
#let imagpart = math.op("Im")

// Format user-supplied values as written (strings retain trailing zeroes).
// Unit can be text or inline content containing superscripts, e.g. [cm#super[−1]].
#let quantity(value, unit, uncertainty: none) = {
  let render(x) = if type(x) == int or type(x) == float { str(x) } else { x }
  box[
    #if uncertainty == none { render(value) } else {
      [(#render(value) ± #render(uncertainty))]
    }#h(0.2em)#unit
  ]
}

#let scientific(mantissa, exponent) = {
  assert(type(exponent) == int, message: "Exponent must be an integer.")
  box[#mantissa × 10#super(str(exponent))]
}

// Structured stoichiometry, not a general chemical-expression parser.
// Use element/count pairs. Groups, isotopes and reaction arrows may use native
// Typst markup/math instead of extending this restricted helper.
#let molecule(charge: none, ..atoms) = {
  assert(atoms.pos().len() > 0, message: "At least one element/count pair is required.")
  box({
    for atom in atoms.pos() {
      let (symbol, count) = atom
      assert(type(symbol) == str and symbol.match(regex("^[A-Z][a-z]?$")) != none, message: "Invalid element symbol syntax.")
      assert(type(count) == int and count > 0, message: "Stoichiometric count must be a positive integer.")
      text(style: "normal", symbol)
      if count != 1 { sub(str(count)) }
    }
    if charge != none { super(charge) }
  })
}

#let partialderiv = partial-deriv
