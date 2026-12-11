# Zotero 連携

## 導入
1. https://www.zotero.org/ から Zotero を導入する．
2. https://retorque.re/zotero-better-bibtex/ から利用中の Zotero に対応する Better BibTeX を導入する．
3. 論文専用のコレクションを作り，文献を登録する．
4. コレクションを Better BibLaTeX 形式でエクスポートし，Keep updated を選ぶ．出力先はリポジトリ内の src/references/references.bib．
5. 本文中で @citation-key と記述し，固定 CLI でビルドする．

エクスポートの仕組み：https://retorque.re/zotero-better-bibtex/exporting/auto/

## 引用キー
既存のキーを優先する．キーの一括再生成は既存原稿の参照を壊す可能性がある．自動エクスポートされたファイルを手動編集するのではなく Zotero 側の元データを修正する．
Tinymist の補完と再プレビューは GUI 実機確認が必要．

## スタイル
src/template/thesis-numeric.csl は旧 biblatex numeric-comp の設計意図を参考にした独自実装．初出順の番号，範囲圧縮，論文名，雑誌名，巻号，ページ，年，DOI を表示する．URL・ISBN・eprint は表示しないため，オンライン資料で URL が必要なら CSL を編集する．旧版と文字単位の一致は要求しない．
公式資料：https://typst.app/docs/reference/model/bibliography/ ，https://docs.citationstyles.org/en/stable/specification.html

## 検証範囲
テストデータは公開用に作成した架空文献であり，旧リポジトリの個人文献データをコピーしていない．
CI は PDF のテキスト抽出により引用順・圧縮・DOI・不要フィールド・未引用文献の除外を検査する．
Zotero の実際の自動エクスポートとプレビューの再読み込みは未検証．

## 注意
自動エクスポートには未公開文献名・メモ・添付ファイルのローカルパスなどが含まれ得る．共有・公開する前に内容を確認すること．個人の論文リポジトリは原則 private とする．
