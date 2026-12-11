# 設計仕様（初期版）

## 目的
ashihara-lab/thesis-dev-docker-v2 の設計思想を継承し，学生が環境構築から学位論文完成まで自力で進められる環境を提供する．
既存 LaTeX とのソース互換性・完全な外観一致は要求しない．既存リポジトリは変更しない．

## 原則
- ローカル優先，無料，GitHub テンプレートとして独立配布．
- コンパイラ・フォントはプロジェクトローカルに取得し，システム環境を変更しない．
- バージョン固定とシステムフォント探索の無効化を提出用ビルドに適用する．
- メタデータ，本文，組版，記法，文献を分離する．
- 全文書をプレビューし，章単体ビルドを必須にしない．
- ガイドは論文と同じ組版モジュールを使用するが，別のエントリーポイントから生成する．
- 初期状態で空に近い論文と機能を示すガイドを両方ビルドできる．
- Zotero を文献データの管理元とし，BibLaTeX ファイルをインターフェースとする．
- AI は同じビルドコマンドで変更の検証ができる．
- 修論・博論の表紙，和文組版，物理記法，相互参照，付録，製本を段階的に検証する．

## 初期実装の判断
Typst 0.15.1 を固定する．Noto CJK 日本語の明朝・ゴシックを取得する．欧文・数式は Typst 同梱フォントを使用する．原ノ味や XITS との外観一致は今後検討する．Python 標準ライブラリの単一スクリプトを初期のクロスプラットフォーム共通実行基盤とする．Python を用いない導入経路や任意 Dev Container は今後検討する．
依存ファイルの取得元はバージョンと SHA-256 で固定する．署名検証までは実装していない．
Tinymist の内蔵エンジンは CLI と異なる場合があるため，正本は CLI PDF とする．

## Toolchain integrity

The checksum manifest is based on the [inventory run](https://github.com/ashihara-lab/thesis-dev-typst/actions/runs/48717089034). All six compiler archives matched GitHub release API published digests. The extracted executables and versioned Noto font/license files were hashed in CI. Font hashes establish the expected downloaded bytes, not independent publisher signatures. Do not silently regenerate the lock at installation time. Maintainers can dispatch the inventory workflow and review the evidence before changing the lock. Tests cover altered/missing files and compare repeated and cross-platform final PDF SHA-256 values. The GUI compiler remains separate from the canonical CLI.
