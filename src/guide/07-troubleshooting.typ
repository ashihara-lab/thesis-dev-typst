= ビルド・トラブル対応・提出前確認

== ビルドの基本

左下の Build は選択中の章またはガイドを生成し，それ以外では全文を生成する．PDF は build/ に保存され，自動では開かない．全文を生成するには main.typ を開いて Build を押すか，既定ビルドタスクを使う．

専用 VS Code の Tasks: Run Task から Typst: Check environment，Typst: Build thesis，Typst: Build all PDFs，Typst: Regression tests を選択する．既定の厳格ビルドは Cmd+Shift+B / Ctrl+Shift+B で実行する．固定 CLI による連続更新には Typst: Watch thesis を選択し，タスクを停止して終了する．システムの Python は使用しない．

Tinymist の対話的プレビューと watch は別の仕組みである．提出前には通常の厳格ビルドを行う．

== エラーの読み方

最初に表示されたエラーのファイル名・行番号・内容を確認する．後続エラーは最初の問題に起因することがある．

#figure(table(
  columns: (1fr, 1.5fr),
  stroke: none, inset: 6pt,
  table.hline(), [症状], [確認すること], table.hline(),
  [専用 Python が見つからない], [Setup の実行結果とエラーログ],
  [SHA-256 mismatch], [配布元と破損ファイル．検査を無効化しない],
  [file not found], [相対パス・大文字小文字・ルート],
  [unknown variable], [関数名・import・数式モードの構文],
  [引用・参照が解決しない], [ラベル・引用キー・include・文献ファイル],
  [フォント警告], [setup/check とフォント設定],
  [プレビューと PDF が異なる], [内蔵エンジンと固定 CLI の差],
  table.hline(),
), caption: [代表的な症状と確認項目．])

通常起動は不整合を検出した場合に停止する．専用エディタを閉じ，Setup を実行すると破損した固定 Typst・フォントを検証済み配布物で置き換える．Python・エディタ本体の不整合は docs/setup.md の復旧手順を参照する．生成 PDF の再作成だけが必要なら build を実行する．原稿や文献ファイルを消さないこと．失敗時は以前の PDF が残る場合があるため，ビルドの終了状態を確認する．

== 提出前チェック

- 最新の専攻・大学の提出要領を確認したか．
- 学位種別，題目，著者，所属，提出日が正しいか．
- 要旨，目次，本文，謝辞，参考文献，付録の順序は適切か．
- 厳格ビルドで警告・エラーが残っていないか．
- 数式・図表・文献の参照が正しく，意図しない欠落がないか．
- PDF 全体を目視し，余白，改ページ，文字化け，図の見やすさを確認したか．
- 印刷所指定の寸法と背表紙の向きを確認したか（製本時）．
- 提出先の PDF 標準やファイル名の制約を確認したか．

公式資料は #link("https://typst.app/docs/")[Typst]，#link("https://code.visualstudio.com/docs")[VS Code]，#link("https://www.zotero.org/support/")[Zotero]，#link("https://retorque.re/zotero-better-bibtex/")[Better BibTeX] を参照する．
