= 執筆を始める

== この環境の目的

本ガイドは学位論文と同じ組版モジュールを用いる．ソースを開き，記述と出力の対応を確認できる．大学・専攻の公式テンプレートではない．

== 最初のビルド

Python 3.9 以上と VS Code を用意する（新規導入はサポート中の 3.11 以上を推奨）．Git は履歴管理する場合のみ必要．ZIP を展開し，VS Code を開く前に macOS は `Setup-macOS.command`，Windows は `Setup-Windows.cmd` を実行する．初期化・Tinymist 導入後に VS Code が開く．以下は手動初期化の場合のコマンドである．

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

OS 別手順は `docs/setup.md` から参照できる．GUI は実機未検証．
