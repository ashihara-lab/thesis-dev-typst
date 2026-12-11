#import "../template/physics.typ": *
#import "../template/figures.typ": panel, panel-figure, scientific-table

= 物理学の記法と図表

== 量子力学・電磁気学

Typst 標準の数式記法を優先し，文書固有の規約だけを独自関数で共通化する．

```typst
$ ket(psi) = sum_n c_n ket(n) $
$ matrixelement(e, H, g) $
$ i ℏ deriv(rho, t) = commutator(H, rho) $
```

$ ket(psi) = sum_n c_n ket(n) $
$ matrixelement(e, H, g) $
$ i ℏ deriv(rho, t) = commutator(H, rho) $

複数行の式は整列位置を `&` で指定する．

$ nabla dot vector(D) &= rho,
  \
  nabla times vector(H) &= vector(J) + partialderiv(vector(D), t) $ <eq-maxwell>

@eq-maxwell のように式全体を参照できる．行列の例：

$ rho = mat(rho_(g g), rho_(g e); rho_(e g), rho_(e e)) $

== 数値・単位・化学式

値と単位を一体として改行しないための簡易関数を用意している．
有効数字を保つ場合は数値を文字列で指定する．丸め，単位変換，不確かさの伝播は行わない．

```typst
#quantity("4.50", "µm", uncertainty: "0.05")
#quantity(scientific("1.20", 9), "V/m")
#molecule(("C", 1), ("O", 2))
```

波長 #quantity("4.50", "µm", uncertainty: "0.05")，
電場 #quantity(scientific("1.20", 9), "V/m")，
波数 #quantity("2350", [cm#super[−1]])，
化学式 #molecule(("C", 1), ("O", 2))，
イオン #molecule(("N", 1), ("H", 4), charge: [+])．

反応式や複雑な構造は手動で組版するか，必要に応じて専門パッケージを採用する．

#pagebreak(weak: true)

== ベクトル画像とサブ図

SVG を直接読み込む．PDF 画像の埋め込みにも対応するが，PDF/A・PDF/UA などの標準指定や PDF のバージョンには制約がある．

#panel-figure((
  panel(image("assets/optics-demo.svg", width: 100%), caption: [光学配置の模式例]),
  panel(rect(width: 100%, height: 30mm, fill: rgb("#e8f3ee"), stroke: 0.6pt), caption: [試料部の模式例]),
), caption: [図を複数パネルにまとめる例．]) <fig-panels>

参照は @fig-panels (a) のように親図とパネル記号を組み合わせる．
現段階では個々のパネルへの独立した自動参照は提供しない．

== 表

#figure(
  scientific-table(
    ([量], [値], [単位]),
    (([中心波長], [4.50], [µm]), ([時間幅], [100], [fs]), ([波数], [2350], [cm#super[−1]])),
  ),
  caption: [数値・単位を分離した表．],
) <tab-physical>

@tab-physical は列を右揃えする例であり，小数点位置の自動整列はまだ提供しない．
