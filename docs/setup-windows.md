# Windows

1. Python 3.9 以上（新規導入はサポート中の 3.11 以上を推奨）を https://www.python.org/downloads/windows/ から導入し，Python Launcher（py）を使えるようにする．VS Code は https://code.visualstudio.com/ から導入する．
2. 配布ZIPを展開する．Git で履歴管理する場合のみ Git が必要．
3. VS Code を開く前に `Setup-Windows.cmd` をダブルクリックする．固定CLI・日本語フォント・初回PDFの生成，Tinymist の導入，VS Code の起動を行う．
4. 章ファイルを開いて右上の虫眼鏡を押す．保存で更新する．既にフォルダーを開いていた場合は Developer: Reload Window を実行する．

手動実行・任意の Build ボタン導入は展開先の PowerShell で次を実行する．

```powershell
py -3 tools/setup_student.py --with-buttons
```

CLIのみなら `py -3 tools/project.py init`．エラー時は表示内容を確認し再実行する．SHA-256 不一致時はエラーで指定された破損ファイルのみ削除して再実行する．
WSL，Docker Desktop，TeX Live，PowerShell実行ポリシーの変更は不要．OneDrive の同期競合や長いパスの問題があれば短いローカルのパスを利用する．
