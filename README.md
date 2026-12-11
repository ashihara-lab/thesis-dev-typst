# thesis-dev-typst

物理系の修士・博士論文を対象とする，ローカルファーストの Typst 執筆環境．現在は開発段階であり，東京大学・物理工学専攻の公式テンプレートではありません．最新の提出規定への適合は未検証です．[提出規定との照合状況](docs/submission.md) を参照してください．

## 試験配布

候補版のソースZIP・サンプルPDFは，成功した開発CIの release-candidate artifact から取得できます．[配布とリリース手順](docs/release.md) を参照してください．正式Releaseは別途作成します．学生用コピーでは開発用CIは自動実行されません．

## クイックスタート

1. 配布ZIPを展開する．Python，VS Code，Git，Homebrew などの事前導入は不要．
2. macOS は `Setup-macOS.command`，Windows は `Setup-Windows.cmd` をダブルクリックする．Linux は `bash tools/portable-bootstrap.sh`．
3. 固定版Python，Typst，フォント，VS Code，Tinymistをプロジェクト内部に取得・検証し，専用VS Codeを起動する．初回のみネット接続が必要．
4. `src/chapters/01-introduction.typ` を開き，右上の虫眼鏡でライブプレビューする．保存で更新される．最初に `build/guide.pdf` を参照する．
5. 次回以降は `Open-macOS.command` または `Open-Windows.cmd` をダブルクリックする（Linux: `bash tools/portable-bootstrap.sh --open-only`）．

システムのPATH・フォント・既存エディタ設定は変更しない．固定版CLIでの提出用PDF生成は Cmd+Shift+B / Ctrl+Shift+B．専用エディタに限定し，拡張機能の自動更新を無効化する．
GUI・対応OS/CPUの実機検証状況は [専用環境の設計](docs/portable-environment.md) を参照．この開発版は正式リリース前である．

## 執筆

- src/metadata.typ：著者，題目，学位種別など
- src/main.typ：本文各章の順序
- src/chapters/：論文本文
- src/template/：組版，フォント，番号，独自関数
- src/references/references.bib：Zotero / Better BibTeX の出力先
- src/guide.typ：独立した使用ガイドのエントリーポイント

参考文献は Zotero の Better BibLaTeX 自動エクスポート（Keep updated）で管理する．既存の引用キーを利用し，本文では @citation-key と記述する．既定の引用スタイルは独自 CSL（引用順の番号，連続番号圧縮，DOI 表示）です．詳細は [Zotero 連携](docs/zotero.md) を参照してください．すべての Better BibLaTeX フィールドの互換性や GUI の動作は未検証です．

詳細は [設計仕様](docs/DESIGN.md)，[環境構築](docs/setup.md)，[開発計画](docs/ROADMAP.md) を参照．

## 検証

`python3 tools/project.py build test --strict` で章ごとのカウンタと付録への切り替えを検証する．学位種別は `src/metadata.typ` の `degree-type` で切り替える．


## 製本

表紙と背表紙は独立して出力できます．`src/metadata.typ` の binding-info で仕上がり寸法，背幅，塗り足しを設定します．既定値は例示であり，印刷所への提出前に寸法・向き・文字の収まりを必ず確認してください．

```sh
python3 tools/project.py build cover --strict
python3 tools/project.py build spine --strict
```

## 物理学の記法・図表

`src/template/physics.typ` と `src/template/figures.typ` に文書内の記法を統一するための軽量関数を用意しています．詳細と実際の出力例は使用ガイド第3章を参照してください．単位・化学式の関数は限定的な組版補助であり，siunitx や mhchem の完全な代替ではありません．

## 品質保証

[品質保証と長文性能](docs/quality.md) に，PDF 実出力検査と合成原稿のベンチマーク方法を記載しています．実原稿の組版品質・プレビュー性能は別途評価が必要です．

## 使用ガイドの構成

初期化で生成する guide.pdf は7章構成です．初回ビルド，Typst の基本記法，物理学の数式・図表，Zotero，論文の構成，組版の変更，トラブル対応・提出前チェックを収録しています．章・付録のひな型は src/templates/ に，論文用の図は src/figures/ に用意しています．

初期化・メタデータ変更・章と付録の追加・引用の追加・製本寸法変更・エラーからの復旧を，独立した試験用ディレクトリでCI検証します．

## 章単体の確認

`src/chapters/` の章を開き，任意の Action Buttons の Build chapter または Tasks: Run Task の Typst: Build chapter を実行します．出力は `build/chapters/章名.pdf` です．章内の番号・文献は独立して計算され，他章への参照がある場合は全文の Build thesis が必要です．提出には必ず全文のPDFを使用してください．

## PDFの表示

Build thesis / Build chapter / Build guide のVS Codeタスクは成功後に対応するPDFを開きます．VS Code 1.149以降の標準PDFプレビューはファイル更新時の表示位置を保持します（公式リリースノート https://code.visualstudio.com/updates/v1_149 ）．VS Code CLIが見つからない場合はOSのPDFビューアを使用します．章を再ビルドするときは章のソースタブを選択してください．CLIは通常表示せず，単独のPDFに対して --open を指定した場合だけ表示します．GUIの自動表示・更新は実機未検証です．

## 章のライブプレビュー

各章は共通スタイル・参考文献を読み込む独立文書です．本文は chapter-body の角括弧内に記述し，main.typ からはその変数を import して挿入します．章のソースを開いて，別のメインファイルが pin されていれば Typst Unpin Main を実行し，Typst Preview: の VS Code 内プレビューを開始してください．保存で表示を更新する設定です．他章参照を含む場合は main.typ の全文プレビューを使います．通常の保存時はPDFを書き出さず，固定CLIでのPDF生成はビルドボタンを使います．
