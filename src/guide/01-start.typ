= 執筆を始める

== この環境の目的

本ガイドは学位論文と同じ組版モジュールから生成される．文章を読むだけでなく，対応するソースを開き，記述と出力の対応を確認できる．大学・専攻による公式テンプレートではないため，提出要領との照合は別途必要である．

== 最初のビルド

Windows，macOS，Linux で Python 3.10 以上と VS Code を用意する．Git による履歴管理を行う場合は Git も導入する．GitHub のテンプレートから自分専用の非公開リポジトリを作成するか，ZIP を展開する．VS Code では個別のファイルではなくリポジトリのルートを開く．推奨拡張機能 Tinymist を導入する．

macOS / Linux のターミナル：

```sh
python3 tools/project.py init
```

Windows の PowerShell：

```powershell
py -3 tools/project.py init
```

初回に固定版の Typst と日本語フォントを取得する．SHA-256 検証に失敗したファイルは使用しない．Docker，TeX Live，システムフォントの追加登録は不要である．

== 生成物

#figure(table(
  columns: (auto, 1fr),
  inset: 6pt, stroke: none,
  table.hline(),
  [ファイル], [用途],
  table.hline(),
  [`build/guide.pdf`], [本ガイド],
  [`build/thesis.pdf`], [学位論文本体],
  [`build/cover.pdf`], [製本用表紙],
  [`build/spine.pdf`], [製本用背表紙],
  table.hline(),
), caption: [初期化により生成される PDF．])

== 最初に編集するファイル

```text
src/
  metadata.typ          著者・題目・学位種別
  main.typ              文書全体の構成
  frontmatter/          要旨など
  chapters/             本文各章
  backmatter/           謝辞・付録
  references/           Zotero の文献出力
  figures/              自分の図
  template/             組版・物理記法
  guide/                このガイドの原稿
```

通常はメタデータ・本文・図・文献のみ編集する．ガイドを削除する必要はない．まず `metadata.typ` の著者と題目を変更し，本文をビルドして表紙に反映されることを確かめる．修士論文は `degree-type` を `"master"` に，博士論文は `"doctor"` に設定する．

=== 日常の執筆

VS Code の既定ビルドタスクは Windows/Linux では Ctrl+Shift+B，macOS では Cmd+Shift+B で実行できる．提出用 PDF の正本は固定 CLI から得る．Tinymist の内蔵コンパイラは固定版と異なる可能性がある．

環境構築と GUI 操作の詳細はリポジトリ内の `docs/setup.md`，`docs/setup-macos.md`，`docs/setup-windows.md` を参照する．GUI の実機動作は未検証である．
