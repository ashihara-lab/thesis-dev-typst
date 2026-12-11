# macOS

1. ターミナルを開き，`uname -m` で CPU を確認する（arm64 または x86_64）．
2. `python3 --version` が 3.10 未満または利用できなければ https://www.python.org/downloads/macos/ から導入する．
3. https://code.visualstudio.com/ から VS Code を取得して Applications に移動する．
4. Git を利用する場合は `git --version` で確認する．必要に応じて Command Line Tools（`xcode-select --install`）を導入する．ZIP 利用の場合は不要．
5. VS Code で展開・clone 済みのリポジトリ全体を開く．推奨拡張機能の Tinymist をインストールする．
6. Terminal > New Terminal で次を実行する．

```sh
python3 tools/project.py init
```

正常なら build/guide.pdf と build/thesis.pdf が生成される．
追加の MacTeX，Docker Desktop，システムフォント登録は不要．
コマンドが見つからない場合はターミナルを開き直し，Python のバージョンを確認する．
CPU/OS の不一致やセキュリティ警告が発生した場合は公式配布元とハッシュを確認する．OS のセキュリティ機構を一律無効化しない．
