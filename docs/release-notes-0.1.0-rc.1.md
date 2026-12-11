# v0.1.0-rc.1 — 研究室向け試験配布

## 使い方

Assets の thesis-dev-typst-0.1.0-rc.1.zip を取得して展開し，OSに対応する Setup ランチャーをダブルクリックする．初回はネット接続が必要．次回から Open ランチャーを使用する．詳細は docs/setup.md．GitHubで原稿を管理する場合はTemplateからPrivateリポジトリを作成してcloneし，同じSetupを実行できる（docs/setup-github.md）．Templateの公開設定と独立した受入試験は別途行う．

## 主な機能

- 固定版Typst・日本語フォント・Python・専用VS Code・Tinymistを自動取得し，固定SHA-256で検証する．システムのPATH・フォント・通常のVS Code設定を変更しない設計．
- 章単体の右ペーンライブプレビュー，保存時更新，単一Buildボタン．生成PDFは自動表示しない．
- macOSのIPC短縮，Windowsの深いパスの自動短縮．画像付きmacOS手順，独立した使用ガイド，論文本体・表紙・背表紙のサンプル．

## 確認済みと未確認

候補a763a02で全10 CIジョブ成功．3 OSの固定CLI出力一致，配布ZIP，環境整合性，Windowsの深いパスを検証した．Apple Silicon MacとWindows x64の初回起動・GUI・ビルドを利用者が確認済み．MacはWi-Fi切断後のOpen・プレビュー・ビルドも成功．Windowsの物理的なネット切断後のGUI，独立したOpen再起動，既存VS Codeとの共存，その他のOS/CPUの実機GUI，Zoteroの全機能，最新の大学・専攻の提出要領への適合は未確認．詳細はdocs/gui-checklist.md．

本版は試験配布用であり，東京大学・物理工学専攻の公式テンプレートではない．学生の未公開原稿や研究データを公開しないこと．
