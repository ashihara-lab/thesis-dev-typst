= ビルド・トラブル対応・提出前確認

== ビルドの基本

```sh
python3 tools/project.py check
python3 tools/project.py build thesis --strict
python3 tools/project.py build --strict
python3 tools/project.py build test --strict
```

check は固定 CLI とフォントの整合性を検査する．build thesis は本文だけ，build は全 PDF，build test は Typst 回帰テストを生成する．strict は Typst の警告でも停止する．Windows では python3 を py -3 に置き換える．

固定 CLI による連続更新は次のコマンドで開始し，Ctrl+C で停止する．

```sh
python3 tools/project.py watch thesis
```

Tinymist の対話的プレビューと watch は別の仕組みである．提出前には通常の厳格ビルドを行う．

== エラーの読み方

最初に表示されたエラーのファイル名・行番号・内容を確認する．後続エラーは最初の問題に起因することがある．

#figure(table(
  columns: (1fr, 1.5fr),
  stroke: none, inset: 6pt,
  table.hline(), [症状], [確認すること], table.hline(),
  [Python が見つからない], [Python の導入状況とコマンド名],
  [SHA-256 mismatch], [配布元と破損ファイル．検査を無効化しない],
  [file not found], [相対パス・大文字小文字・ルート],
  [unknown variable], [関数名・import・数式モードの構文],
  [引用・参照が解決しない], [ラベル・引用キー・include・文献ファイル],
  [フォント警告], [setup/check とフォント設定],
  [プレビューと PDF が異なる], [内蔵エンジンと固定 CLI の差],
  table.hline(),
), caption: [代表的な症状と確認項目．])

破損が確認された取得ファイルは，取得元の正当性を確認した上で該当ファイルだけ削除し setup を再実行する．生成 PDF の再作成だけが必要なら build を実行する．原稿や文献ファイルを消さないこと．

== 提出前チェック

- 最新の専攻・大学の提出要領を確認したか．
- 学位種別，題目，著者，所属，提出日が正しいか．
- 要旨，目次，本文，謝辞，参考文献，付録の順序は適切か．
- 厳格ビルドで警告・エラーが残っていないか．
- 数式・図表・文献の参照が正しく，意図しない欠落がないか．
- PDF 全体を目視し，余白，改ページ，文字化け，図の見やすさを確認したか．
- 印刷所指定の寸法と背表紙の向きを確認したか（製本時）．
- 提出先の PDF 標準やファイル名の制約を確認したか．

== 公式情報

- Typst の言語仕様・チュートリアル： https://typst.app/docs/
- VS Code： https://code.visualstudio.com/docs
- Zotero： https://www.zotero.org/support/
- Better BibTeX： https://retorque.re/zotero-better-bibtex/

本ガイドは開発中のテンプレートに対応している．提出要領や GUI の変更に対して自動的に適合することを保証するものではない．
