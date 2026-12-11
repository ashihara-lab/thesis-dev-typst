= 執筆を始める

== この環境の目的

本ガイドは学位論文と同じ組版モジュールを用いる．ソースを開き，記述と出力の対応を確認できる．大学・専攻の公式テンプレートではない．

== 最初のビルド

配布 ZIP を展開するか，GitHub Template から作成した Private リポジトリを clone する（詳細は `docs/setup-github.md`）．macOS では `Setup-macOS.command`，Windows では `Setup-Windows.cmd` をダブルクリックする．Linux では `bash tools/portable-bootstrap.sh` を実行する．Python，VS Code の事前導入は不要である．ZIP 経路では Git も不要である．

固定版 Python，VS Code，Tinymist，Typst，日本語フォントを取得する．SHA-256 検証に失敗した配布物は使用しない．システムフォントや PATH を変更しない．初回のセットアップ後は専用エディタが起動する．次回は OS に対応する Open ランチャーを実行する．

macOS の Gatekeeper による警告が出た場合は，配布元を確認し，`docs/setup-macos.md` の画像付き手順を参照する．セキュリティ機能全体は無効化しない．初回の VS Code が Restricted Mode の場合も，配布元を確認したうえで当該フォルダーのみ信頼する．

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

章ファイルを開いて右上のプレビューボタンを押すと，保存時にライブプレビューが更新される．左下の Build ボタンは章・ガイド・全文を開いているファイルに応じて生成する．生成 PDF を自動表示しない．全文を明示的に生成する VS Code の既定ビルドタスクは Windows/Linux では Ctrl+Shift+B，macOS では Cmd+Shift+B で実行できる．提出用 PDF の正本は固定 CLI から得る．Tinymist の内蔵コンパイラは固定版と異なる可能性がある．

OS 別手順は `docs/setup.md` から参照できる．Apple Silicon Mac では初回起動・ライブプレビュー・ビルド UI を実機確認済み．Wi-Fi 切断後の再起動・プレビュー・ビルドも利用者が確認済み．Windows x64 でも長い展開先の自動短縮・初回起動・ビルド UI を利用者が確認済み．Windows の物理的なネット切断後の GUI 起動は未確認である．
