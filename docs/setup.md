# 環境構築

Windows・macOS・Linux 共通：Python 3.10 以上（https://www.python.org/downloads/），VS Code（https://code.visualstudio.com/），必要に応じ Git（https://git-scm.com/）を用意する．
Windows は PowerShell で py -3 --version，macOS/Linux はターミナルで python3 --version を確認する．
VS Code でリポジトリ全体を開き，Tinymist Typst をインストールする．
README の setup/build コマンドを実行する．

取得先は .tools/ と fonts/，出力先は build/．これらは Git 管理外であり，システムへのインストールは行わない．
失敗した場合はネットワーク接続と空き容量を確認し，setup を再実行する．
コンパイラの手動取得元は https://github.com/typst/typst/releases/tag/v0.15.1 ．
初期版で対象とする CPU は x86_64 と arm64．GUI 動作は未検証．
