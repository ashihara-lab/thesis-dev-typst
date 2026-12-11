# 試験配布とリリース

現行版は 0.1.0-rc.1 の候補版である．GitHub Release とタグが作成されるまでは正式公開版とは扱わない．最新の提出規定との照合は未完了．Macの基本GUIとWi-Fi切断後の再起動・ビルドは利用者確認済み．Windows GUIは未確認である（[検証状況](gui-checklist.md)）．

## 利用者向け

- GitHub の Actions から成功した Build Typst documents 実行を開き，release-candidate artifact を取得する．GitHub のログインが必要になることがある．artifact の保持期間は30日．
- 外側の artifact ZIP を展開し，中の thesis-dev-typst-0.1.0-rc.1.zip を展開する．こちらが執筆環境であり，guide.pdf 等は閲覧用サンプルである．
- source-manifest.json には対象コミット，バージョン，ソースZIPのSHA-256が記録されている．pdf-sha256.json は4種類の生成PDFのハッシュ．performance-report.json はUbuntuでの合成原稿の測定結果．
- ソースZIPには取得済みコンパイラ，フォント，生成物，Git履歴を含めない．初期化時に公式配布元から取得する．
- 展開後，OS用セットアップランチャーを実行してから執筆する．Python と VS Code の事前導入は不要．研究原稿は公開しないこと．

## CI の運用

開発用の3 OS回帰テストは ashihara-lab/thesis-dev-typst のみを対象とする．学生用コピーでは開発時の固定サンプルを前提とする回帰テストが自動実行されない．
学生用コピーの Actions では Build student thesis (manual) を任意で実行できる．PDFアップロードは既定で無効であり，明示的に選択した非公開リポジトリでのみ実行する．ただしビルドエラーのログにも原稿内容が含まれる可能性があるので，個人の論文リポジトリは非公開を原則とする．ローカルビルドなら Actions は不要．

## 保守者向け

1. main の全 CI 成功を確認する．package ジョブは独立したZIPから専用環境のランチャー経路で新規取得・初期化し，4 PDFのSHA-256を既存CI出力と比較する．
2. release-candidate を取得し，ソースZIPの内容・ハッシュ・対象コミット・公開範囲を確認する．
3. GUI の検証と残る制約を明記し，試験配布への合意後に対象コミットをタグ付けする．候補版は GitHub の Pre-release として登録する．
4. Release にソースZIP，サンプルPDF，source-manifest.json，pdf-sha256.json，performance-report.json を添付する．CI artifact は永続配布先ではない．
5. バージョン更新時は VERSION を変更し，変更内容を記録する．利用中の学生リポジトリを強制更新しない．

公開前チェック：未公開原稿・個人の文献データ・認証情報・フォントファイル・実行ファイルが配布ZIPに入っていないこと．
packaging はコミット済みファイルを対象とする．許可ディレクトリに置かれた機密情報を自動判別するものではないため，保守者のレビューは必要である．
