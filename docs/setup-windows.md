# Windows

1. 配布ZIPを短いパスに展開する．例：`%USERPROFILE%\thesis`（`Setup-Windows.cmd` が直下にある状態）．Windows版は展開先の絶対パスを60文字以下に制限する．外側のZIPと内側のZIPのフォルダーを重ねたまま実行しない．
2. Setup-Windows.cmd をダブルクリックする．
3. 初期化と専用VS Codeの起動後，Restricted Mode の場合は配布元を確認して当該フォルダーのみ Trust する．
4. 章ファイルを開き，右上のプレビューボタンを押す．保存すると更新される．
5. 左下の Build は選択中のファイルに応じて章・ガイド・全文のPDFを生成する．PDFは自動表示しない．全文ビルドは Ctrl+Shift+B でも実行できる．
6. 次回は Open-Windows.cmd をダブルクリックする．

Python，VS Code，Git，WSL，wingetは不要．Windows標準のPowerShellとtarを使用する．セキュリティ機構は無効化しない．対応するWindowsのバージョン・CPUの実機検証は未完了．

## パス長エラー

Windowsの従来APIには長いパスに対する制約があり，固定PythonやVS Codeの内部には深い階層がある．60文字は本配布物の保守的な展開先上限であり，Windows一般の仕様上限ではない．長すぎる展開先はダウンロード前に拒否する．旧候補で `Unexpected runtime entry` や `Remove-Item` のパスエラーが発生した場合は，短い場所に内側のZIPを新規展開してSetupを実行する．失敗した .tools をコピーしない．原稿のある環境は削除せず，必要な原稿を別途退避する．レジストリやグループポリシーの変更は不要．
