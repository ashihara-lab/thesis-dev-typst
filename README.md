# thesis-dev-typst

物理系の修士・博士論文を対象とする，ローカルファーストの Typst 執筆環境．現在は開発段階であり，東京大学・物理工学専攻の公式テンプレートではありません．最新の提出規定への適合は未検証です．[提出規定との照合状況](docs/submission.md) を参照してください．

## 試験配布

候補版のソースZIP・サンプルPDFは，成功した開発CIの release-candidate artifact から取得できます．[配布とリリース手順](docs/release.md) を参照してください．正式Releaseは別途作成します．学生用コピーでは開発用CIは自動実行されません．

## クイックスタート

1. 配布用ZIPを展開するか，自分専用の非公開リポジトリを作成する．Git は履歴管理する場合のみ必要．
2. Python 3.9 以上（新規導入はサポート中の 3.11 以上を推奨）と VS Code を用意する（[macOS](docs/setup-macos.md) ／ [Windows](docs/setup-windows.md)）．Windows は Python Launcher（py）も必要．
3. VS Code で作業フォルダーを開く前に，macOS は `Setup-macOS.command`，Windows は `Setup-Windows.cmd` をダブルクリックする．初期化，Tinymist の導入，VS Code の起動を順に実行する．
4. `src/chapters/01-introduction.typ` を開き，エディタ右上の虫眼鏡（Tinymist Preview）を押す．保存でプレビューが更新される．まず build/guide.pdf を参照する．

初回のみ固定コンパイラとフォントを公式配布元から取得し，SHA-256 を検証する．システムフォントや PATH は変更しない．生成物は build/guide.pdf，build/thesis.pdf，build/cover.pdf，build/spine.pdf．
既に同じフォルダーを VS Code で開いていた場合は初期化後に Developer: Reload Window を実行する．初期化前のプレビューでは日本語が欠落することがある．
ランチャーが起動できない場合はターミナルで `python3 tools/setup_student.py`（Windows: `py -3 tools/setup_student.py`）を実行する．`--with-buttons` を付けると任意の Action Buttons も導入する．CLI だけを使うなら `python3 tools/project.py init` でよい．
`src/main.typ` は全文のプレビューに使う．章単体のプレビューでは別文書の pin を解除する．
プレビューは拡張機能内蔵のコンパイラを使うため，提出用 PDF は必ず固定 CLI で生成してください．既定の VS Code ビルドタスク（Ctrl+Shift+B / Cmd+Shift+B）は論文本体を厳格ビルドします．全 PDF の生成・監視などは Tasks: Run Task から選択できます．VsCode Action Buttons を導入すると，ステータスバーの Build thesis ボタンで同じ既定ビルドタスクを実行できます．GUI は実機未検証です．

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
