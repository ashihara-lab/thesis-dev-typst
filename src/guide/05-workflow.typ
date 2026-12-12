= 論文を構成する

== 章の追加と並べ替え

`src/templates/chapter.typ` を `src/chapters/06-extra-experiment.typ` などにコピーする．chapter-body の内部に見出し，ラベル，本文を書く．次に `main.typ` の main-matter 内に import と本文の挿入を追加する．

```typ
#main-matter[
  #import "chapters/01-introduction.typ": chapter-body as introduction
  #introduction
  #import "chapters/02-theory.typ": chapter-body as theory
  #theory
  // 既存の第3〜5章をここに配置する．
  #import "chapters/06-extra-experiment.typ": chapter-body as extra-experiment
  #extra-experiment
  // 謝辞・参考文献・付録はこの後に置く
]
```

ファイル名の数字は整理のためであり，実際の章番号は 本文の挿入順序から自動的に決まる．同じ章を二度読み込まない．通常は全文書をビルドする．章を直接開いて Tinymist Preview で確認できる．保存時に更新する．章ファイルを選択して Build を押すと，章の PDF を生成する．画面は自動で切り替わらない．独立した番号・引用となり，他章への参照は全文ビルドが必要である．

== 前付けと後付け

表紙はページ番号なし，前付けはローマ数字，本文以降はアラビア数字を用いる．要旨は frontmatter 内，謝辞・付録は backmatter 内で編集する．付録を追加する場合は `src/templates/appendix.typ` をコピーし，既存の英字番号へ切り替える処理の後に include する．各付録ファイルで章カウンタをリセットしない．

== 図と文献の管理

画像は figures 以下で章ごとに整理してよい．PNG は画素数を，SVG/PDF はフォントや描画の互換性を確認する．図の元データ・解析スクリプトを保持し，本文で使う図と実験条件が追跡できるようにする．参考文献は Zotero 側で管理する．未公開データや添付ファイルのパスを公開リポジトリへ push しない．

== Git による履歴

GitHub Template を利用する場合は Private リポジトリを作成する．専用 VS Code の Git 統合は既定で無効のため，GitHub Desktop または外部 Git で同期する．変更が小さい単位でコミットする．ステージする内容を確認してからコミットする例：

```sh
git status
git diff
git add src/metadata.typ src/chapters/
git diff --cached
git commit -m "Update thesis draft"
```

生成物 build/，取得ツール .tools/，フォント fonts/ は Git 管理外である．個人の論文リポジトリの公開範囲は提出・共同研究の制約に合わせる．
