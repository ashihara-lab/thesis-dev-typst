#import "../template/chapter-preview.typ": chapter-preview
// Edit the manuscript inside chapter-body. Replace all example content.
#let chapter-body = [
= 理論 <chap-theory>

== 光と物質の相互作用

密度演算子の時間発展は，閉鎖系では次式で記述される．

$ i ℏ (dif rho)/(dif t) = [H, rho] $ <eq-theory>

@eq-theory において，$rho$ は密度演算子，$H$ はハミルトニアンである．緩和や外場による効果を扱う場合は，モデルの仮定に応じて項を追加する．二準位基底での行列表現の例を示す．

$ rho = mat(rho_(g g), rho_(g e); rho_(e g), rho_(e e)) $ <eq-density-matrix>

== 吸収スペクトル

均一媒質の線形吸収を仮定すると，入射強度 $I_0$ と透過強度 $I$ の関係は

$ I / I_0 = exp(-alpha L) $ <eq-transmission>

である．$alpha$ は吸収係数，$L$ は光路長である．ここでは自然対数で定義した光学的厚さ $D = -ln(I/I_0)$ を用いる．

孤立した均一幅の吸収線をローレンツ関数で近似する．

$ D(x) = D_0 gamma^2 / ((x - x_0)^2 + gamma^2) $ <eq-lorentz>

$x$ は波数，$x_0$ は中心波数，$gamma$ は半値半幅である．半値全幅は $2 gamma$ である．非均一幅，装置関数，飽和を無視した説明用モデルであり，実際の測定への適用には検証が必要である．
]

#chapter-preview(chapter-body)
