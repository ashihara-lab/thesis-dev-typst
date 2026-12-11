# 環境構築

配布ZIPを展開し，OS別の Setup を実行する．Python・VS Code・Gitの事前導入は不要．初回はネット接続が必要．

- [macOS](setup-macos.md)
- [Windows](setup-windows.md)
- Linux: `bash tools/portable-bootstrap.sh`

次回から Open ランチャーを使う．Linux は `bash tools/portable-bootstrap.sh --open-only`．Open は不足する依存物を自動取得しない．

## VS Code のタスク

専用VS Codeで Cmd+Shift+B / Ctrl+Shift+B を押すと提出用候補PDFを生成する．コマンドパレットの Tasks: Run Task から Typst: Build chapter，Typst: Build guide，Typst: Build all PDFs，Typst: Check environment 等を選べる．全タスクはプロジェクト内の固定版PythonとTypstを使用する．

章ファイルを開いて右上の虫眼鏡を押すと章単体のライブプレビューが開く．別章の参照は main.typ で確認する．プレビューと固定CLIでの提出用PDF生成は別の経路である．

## 保守・復旧

固定環境は .tools/，フォントは fonts/，生成PDFは build/ に置く．原稿は src/ にある．エラー時に表示されたファイルを確認し，閉じた専用エディタの実行環境だけを再構築する．ハッシュ検査を無効化しない．原稿を削除しない．

[設計・検証状況](portable-environment.md)．
