# 環境構築

配布ZIPを展開するか，[GitHub Template](setup-github.md)から作成したPrivateリポジトリをcloneし，OS別の Setup を実行する．Python・VS Code・Gitの事前導入は不要．初回はネット接続が必要．

- [macOS](setup-macos.md)
- [Windows](setup-windows.md)
- Linux: `bash tools/portable-bootstrap.sh`

次回から Open ランチャーを使う．Linux は `bash tools/portable-bootstrap.sh --open-only`．Open は不足する依存物を自動取得しない．

## VS Code のタスク

専用VS Codeで Cmd+Shift+B / Ctrl+Shift+B を押すと提出用候補PDFを生成する．コマンドパレットの Tasks: Run Task から Typst: Build chapter，Typst: Build guide，Typst: Build all PDFs，Typst: Check environment 等を選べる．全タスクはプロジェクト内の固定版PythonとTypstを使用する．

章ファイルを開いて右上の虫眼鏡を押すと章単体のライブプレビューが開く．別章の参照は main.typ で確認する．プレビューと固定CLIでの提出用PDF生成は別の経路である．

## 保守・復旧

固定環境は .tools/，フォントは fonts/，生成PDFは build/ に置く．原稿は src/ にある．通常起動は取得を行わない．専用エディタを完全に閉じて Setup を再実行すれば，破損した固定 Typst・フォントは検証後に置き換わる．Python・VS Code本体・拡張機能の破損で停止した場合は，エディタを閉じた状態で .tools/portable/ の該当する python，editor，extensions をプロジェクト外へ退避してから Setup を実行する．editor-data は個別の設定なので残す．中断で残ったインストールロックは実行中のセットアップがないことを確認した上でのみ除去する．ハッシュ検査を無効化しない．原稿を削除しない．

[設計・検証状況](portable-environment.md)．

## 詳細診断

macOS/Linux は `/bin/bash tools/portable-bootstrap.sh --diagnose`，Windows は `tools\\portable-bootstrap.cmd --diagnose` を展開先で実行する．取得直後の Python・VS Code・Tinymist のファイル一覧と SHA-256 を照合する（対応する実体のソースがある再生成可能な Python バイトコードキャッシュだけを除外）．ローカルの診断情報は偶発的な破損の検出用であり，悪意あるローカル改変を保証するものではない．診断はダウンロードしない．実行不能な Python は診断も実行できないため，専用エディタを閉じて該当 Python ディレクトリのみ退避後，Setup を実行する．

macOS の IPC パス長制限対策として、OS の /tmp に所有者限定の短いリンク用ディレクトリを作成する．設定・共有ストレージ・一時データの実体はプロジェクト内に保持する．起動失敗時は .tools/portable/gui-startup.log を確認する．ログに環境情報が含まれることがあるため、共有前に個人情報を確認する．

## ビルドボタン

専用 VS Code の下部に Build ボタンを1つだけ表示する．src/chapters 内の .typ なら章，src/guide.typ ならガイド，その他（main.typ・共通設定を含む）なら全文をビルドする．ツールチップに対象を示す．リポジトリ同梱の小規模拡張を専用 Python で VSIX 化し、専用環境にのみ導入する．外部取得や npm は不要．インストール時は同梱ソースと比較し、詳細診断でも照合する．章単体の生成には src/chapters 内の .typ を選択する．全文の明示的なビルドには Cmd+Shift+B / Ctrl+Shift+B を使用する．保存後に既存の固定 CLI タスクを実行する．

初回起動時に Restricted Mode が表示された場合は，配布元を確認して当該ワークスペースだけを Trust する．セキュリティ機能は無効化しない．

ビルドは build/ 内のPDFを生成・更新するだけで，自動表示は行わない．通常の確認には右ペーンのTinymistライブプレビューを使い，提出前など必要なときに生成PDFを直接開く．
