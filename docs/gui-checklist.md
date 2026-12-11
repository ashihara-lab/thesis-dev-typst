# GUI実機検証

CIでの固定CLIビルドとGUI操作の成功は区別する．Apple Silicon Macでは専用Setup起動・ライブプレビュー・章ビルド・ビルドUIの利用者確認を得た．現行仕様は単一BuildボタンとPDF非自動表示．完全オフラインでのOpen・ビルド，Windows GUI，個別の全回帰ケースは未確認．

## VS Code + Tinymist

公式資料（2026-12-11 確認）：https://myriad-dreamin.github.io/tinymist/frontend/vscode.html
設定： https://myriad-dreamin.github.io/tinymist/feature/compiler-settings.html

1. 展開したルートでOS用セットアップランチャーを実行し，初期化・Tinymist の導入・VS Code 起動を確認（Macで確認済み，Windowsは未検証）．
2. 生成された guide.pdf を開く．既にVS Codeでフォルダーを開いていた場合は Reload Window．
3. src/main.typ を開き，コマンドパレットから Typst Pin Main を実行．Typst Preview: の候補からプレビューを開始．
4. src/chapters/01-introduction.typ を編集し，本文全体のプレビュー更新と双方向のソース移動を確認．変更を戻す．
5. 既定ビルドタスクで thesis.pdf が更新されることを確認．同梱のビルドボタン拡張を使用し，main.typ を選択してステータスバーの Build をクリックする．未保存変更が保存され，固定 CLI のログが表示され，build/thesis.pdf が更新されることを確認する．
5a. 章ファイルを開いて Build をクリックし，build/chapters 以下のPDFが更新されることを確認する．PDFが自動で開かず，ソースとライブプレビューの配置が維持されること，他の章のPDFと thesis.pdf が変化しないことも確認する．
6. ガイドを編集・プレビューする際には main の pin を解除し，guide.typ を選択．執筆に戻るときは main.typ を再度 pin する．pin はエディタ再起動後に必要になる場合がある．
7. Typst: Watch thesis を起動して編集でPDFが更新されるか確認し，停止する．

確認記録：OS，CPU，VS Code/Tinymistのバージョン，使用したコミット，実施結果，エラー全文．内蔵コンパイラは固定CLIと同じとは限らない．

## Zotero

1. 試験用コレクションを Better BibLaTeX 形式で Keep updated により references.bib に出力．
2. 既存の引用キーと対応する文献を用意するか，本文のサンプル引用キーを変更．
3. 新規文献を追加し，ファイルが更新されることを確認．
4. Tinymist の引用補完・プレビュー更新，固定CLIのビルドで新規文献が表示されることを確認．
5. 文献情報を変更し，再生成されたPDFに反映されることを確認．

実際の学生の論文を使わず，公開文献の試験用コレクションで行う．

### 章の独立ライブプレビュー

macOS VS Code 1.149.1 の利用者報告：PDFの原子的置換では章PDFの自動再読込が起こらず，直接上書きでは1–2秒白画面になった．そのため執筆時はTinymistのSVGプレビューを優先する．既存のpinを解除し，各章を直接開いて Typst Preview: の内蔵プレビューを開始する．右側に配置し，保存時の自動更新・文献参照・章切り替えを確認する．別章の相互参照があるときはmain.typで確認する．

2026-12-11 Apple Silicon Mac の利用者報告：本リポジトリの新規clone後，初期化前は日本語グリフが欠落．`python3 tools/project.py init`（9.871秒）と `check` が成功し，4 PDFを生成，日本語と章単体のライブプレビューが正常に表示された．虫眼鏡マークから起動できた．新ランチャー，Windows GUI，クロス章参照のGUI操作は未確認．

2026-12-12 Mac実機・候補16d41b2：SetupのIPC準備完了と専用VS Code起動を確認．当該フォルダーを Trust 後，Build thesis / Build chapter の表示，章プレビュー，章ビルドの正常終了をスクリーンショットおよび利用者報告で確認．生成PDFが執筆ペーンに開くため，外部ビューア方式へ変更する．新方式の実機動作は未確認．オフラインOpenとWindows GUIは未確認．

外部ビューア化に伴い旧専用エディタ表示のテストを新しいOS別ディスパッチのテストに統合した．PDFの原子的公開・ビルド失敗時に表示しないことの既存テストは維持する．

外部ビューアが起動することも執筆の妨げになるとの利用者報告を受け，通常ビルドタスクから --open を除去した．ライブプレビューを維持し，生成PDFは必要時のみ手動確認する．修正後の実機検証は未実施．

利用者はPDFの自動表示廃止後の動作に問題がなくなったと報告．追加要望によりボタンを1個に統合した．main.typ，章，guide.typ を切り替えて Build のツールチップ・生成対象・画面配置を確認する．ボタン統合後の実機動作は未確認．

2026-12-12 候補db9f108：利用者が最新のビルドUIに問題がなくなったことを報告（PR #17 コメント7632099213）．3 OSのCI全9ジョブ成功．完全オフライン試験とWindows GUIを未完了として残す．Gatekeeperの初回警告をMac実機で確認し，macOS向けセットアップ手順を追記した．
