= 組版と記法を変更する

== 共通設定の位置

本文の組版は `src/template/style.typ` の thesis-style 関数で管理する．既定の A4 余白，フォント，行間，見出し，式・図表番号はこの関数に集約されている．表紙やヘッダー，前付け・本文のページ番号も同じファイルに定義している．

設定の変更例：

```typ
set page(paper: "a4", margin: (left: 32mm,
  right: 25mm, top: 25mm, bottom: 25mm))
set text(size: 11pt)
set par(justify: true, leading: 0.65em)
show heading.where(level: 1): set text(size: 19pt)
```

これらは thesis-style 関数の内部の記述例である．余白・文字サイズを変える場合は，本文だけでなく表紙，目次，図表，ページ番号への影響も確認する．既定のページ寸法は出力検証の前提なので，変更時にはテストも見直す．

== 局所的な設定

ブロック内部に設定を限定すると，その外側には影響しない．

```typ
#[
  #set text(size: 9pt)
  この段落だけ小さくする．
]
```

#[
  #set text(size: 9pt)
  この段落だけ小さくする．
]

== 物理記法と共通関数

`physics.typ` の関数は必要な章から import する．import はファイルごとに必要である．数学の表記規約は研究分野や論文内の定義に応じて変更できる．

```typ
#import "../template/physics.typ": ket, braket
$ braket(psi, psi) = 1 $
```

新しい関数は小さな例を作ってビルドし，必要なら tests 以下に回帰テストを追加する．単位・化学式の補助関数は数値計算や化学式の妥当性を保証しない．

== 製本用の表紙・背表紙

`metadata.typ` の binding-info で仕上がり寸法，背幅，塗り足し，回転を指定する．12 mm の背幅は例示であって規定値ではない．印刷所の指定を確認し，実際の寸法と文字の向きを確認する．

```sh
python3 tools/project.py build cover --strict
python3 tools/project.py build spine --strict
```

Windows では python3 を py -3 に置き換える．長い題目や小さい背幅で文字が収まらない場合は背表紙のレイアウトを修正する．
