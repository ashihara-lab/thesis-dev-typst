= 参考文献の管理

== Zotero と Better BibTeX

Zotero で論文専用のコレクションを作成し，Better BibTeX 拡張機能を導入する．
コレクションのエクスポートから Better BibLaTeX を選び，Keep updated を有効にする．
出力先は `src/references/references.bib` とする．文献情報の編集は Zotero 側で行う．
引用キーの変更は既存の本文の参照切れにつながるため，執筆開始後は安定したキーを使う．
自動エクスポートはファイルを更新するだけでよい．Git への自動 push は不要であり，未公開の論文には非公開リポジトリを使用する．

== 引用の方法

```typst
@einstein1905
@einstein1905 @dirac1927 @raman1928
@bornwolf1999[p. 1]
```

単独引用：@einstein1905．

連続した引用番号：@einstein1905 @dirac1927 @raman1928．

ページ指定：@bornwolf1999[p. 1]．

離れた番号：@einstein1905 @bornwolf1999．

引用キーが不明なら VS Code の補完候補や Zotero の引用キーを確認する．
補完は Tinymist 側の機能であり，実機確認は今後行う．

== 引用形式の変更

既定のスタイルは `src/template/thesis-numeric.csl` である．初出順の数値引用，連続番号の圧縮，論文タイトル，雑誌名，巻・号，ページ，年，DOI を表示する．
URL，ISBN，eprint は既定では出力しない．ウェブ資料で URL が必要な場合などは CSL を調整する．
IEEE や APS の組み込みスタイルに変更する場合は `main.typ` の bibliography の style 引数を変更する．
旧 LuaLaTeX の numeric-comp と完全に同じ表示を保証するものではない．
