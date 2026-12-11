# Windows

1. PowerShell を開き，`py -3 --version` で Python 3.10 以上を確認する．
2. 未導入なら https://www.python.org/downloads/windows/ から Python を取得し，Python Launcher（py）を利用できるようにする．
3. https://code.visualstudio.com/ から VS Code を導入する．
4. Git で履歴管理する場合は https://git-scm.com/ から Git for Windows を導入する．ZIP 利用の場合は不要．
5. VS Code で展開・clone 済みのリポジトリ全体を開き，推奨拡張機能 Tinymist を導入する．
6. Terminal > New Terminal で次を実行する．

```powershell
py -3 tools/project.py init
```

正常なら build/guide.pdf と build/thesis.pdf が生成される．
WSL，Docker Desktop，TeX Live は不要．PowerShell スクリプトの実行ポリシーを変更する必要もない．
`py` が見つからない場合は Python Launcher の有無を確認し，ターミナルを開き直す．
長いファイル名や OneDrive 等の同期競合に遭遇した場合は，短いローカルのパスへ作業フォルダーを移すことを検討する．
