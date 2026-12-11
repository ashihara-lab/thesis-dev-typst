# macOS

1. Python 3.10 以上（https://www.python.org/downloads/macos/）と VS Code（https://code.visualstudio.com/）を用意する．VS Code は通常 Applications に配置する．
2. 配布ZIPを展開する．Git で履歴管理する場合のみ Git が必要．
3. VS Code を開く前に `Setup-macOS.command` をダブルクリックする．固定CLI・日本語フォント・初回PDFの生成，Tinymist の導入，VS Code の起動を行う．
4. 章ファイルを開いて右上の虫眼鏡を押す．保存で更新する．既にフォルダーを開いていた場合は Developer: Reload Window を実行する．

ダブルクリックで実行できない場合は展開先をターミナルで開いて次を実行する．セキュリティ設定の一律無効化は不要．

```sh
bash Setup-macOS.command
```

任意の Build ボタンも導入する場合は `bash Setup-macOS.command --with-buttons`．CLIのみなら `python3 tools/project.py init`．
エラー時は表示内容を確認し再実行する．SHA-256 不一致時はエラーで指定された破損ファイルのみ削除して再実行する．
MacTeX，Docker Desktop，システムフォント登録は不要．
