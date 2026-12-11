# 環境構築

## 全体の流れ

1. Python 3.9 以上（新規導入はサポート中の 3.11 以上を推奨）と VS Code を用意する（Windows は py も必要）．
2. ZIPを展開するか，自分専用の非公開リポジトリを clone する．
3. VS Codeを開く前にOS用のセットアップランチャーを実行する．Linux は `python3 tools/setup_student.py`．
4. 固定CLI・フォント・初回PDFの生成，Tinymist の導入後に VS Code が開く．既に開いていた場合は Reload Window を実行する．
5. build/guide.pdf を読み，章ファイルの右上の虫眼鏡でプレビューする．

[macOS](setup-macos.md) ／ [Windows](setup-windows.md) ／ Linux は macOS と同じ Python コマンドを利用する．

## コマンド（macOS/Linux，手動・CLIのみ）

```sh
python3 tools/project.py init
python3 tools/project.py check
python3 tools/project.py build thesis --strict
python3 tools/project.py watch thesis
```

Windows は `python3` を `py -3` に置き換える．watch は Ctrl+C で停止する．初期化は setup と全 PDF の厳格ビルドを連続実行する．

## VS Code のタスク

コマンドパレット（Windows/Linux: Ctrl+Shift+P，macOS: Cmd+Shift+P）の Tasks: Run Task を選ぶ．
Typst: Initialize で初期化，Typst: Check environment で環境確認，Typst: Build thesis で提出用候補を生成する．
既定のビルドタスクは論文本体のみ（Windows/Linux: Ctrl+Shift+B，macOS: Cmd+Shift+B）．
全 PDF を更新したいときは Typst: Build all PDFs．

### ワンクリックビルド

任意の [VsCode Action Buttons](https://marketplace.visualstudio.com/items?itemName=seunlanlege.action-buttons) を導入し，必要なら Reload Window を実行する．ウィンドウ下部のステータスバーに Build thesis が表示される設定を用意している．クリックすると保存後に VS Code の既定ビルドタスクが起動し，固定 CLI で build/thesis.pdf を生成する．編集中の章ファイルによらず論文全体が対象．追加拡張機能なしでも既定ショートカットとタスクは利用できる．Tinymist の Export PDF は内蔵コンパイラを使用するため，固定 CLI による正式ビルドとは区別する．ボタンの表示と実機操作は未検証．

Typst: Watch thesis は固定 CLI による PDF 更新であり，Tinymist のインタラクティブプレビューとは別である．

src/main.typ を開き，Typst Pin Main を実行してから Typst Preview: の候補を選ぶ．別の文書を開く場合は Typst Unpin Main を実行する．詳細は [GUI実機検証](gui-checklist.md)．Tinymist の GUI・設定・引用補完の動作は実機未検証．GUI を使わずとも CLI で執筆・ビルドできる．

## 依存物とエラー

コンパイラは .tools/，フォントとライセンスは fonts/，生成物は build/．すべて Git 管理外である．システム PATH やシステムフォントを変更しない．
toolchain.json はバージョン，toolchain-checksums.json は実際の配布ファイルの SHA-256 を保持する．
setup/check/build/watch は固定されたコンパイラとフォントを検査する．
SHA-256 が一致しない場合は使用せず停止する．取得元・ネットワークを確認したうえで，エラーに表示された破損ファイルを削除し，再度 setup する．検査を無効にしないこと．
コンパイラの公式配布元: https://github.com/typst/typst/releases/tag/v0.15.1 ．

## 対応範囲

x86-64 と Arm64 の Windows/macOS/Linux 用公式配布物6種類の存在とハッシュを確認した．
CI は3 OS の各標準ランナーであり，6組み合わせすべての実行保証ではない．

ビルドが失敗した場合，build/ に以前のPDFが残っている可能性がある．ファイルが存在するだけで成功とは判断せず，コマンドの終了状態を確認すること．

### 章だけをPDF化する

`src/chapters/` の章を開き，ステータスバーの Build chapter（またはタスク Typst: Build chapter）を実行する．共通スタイルと文献ファイルを使う独立ビルドであり，番号は章・文献ともローカルに計算される．他章のラベルを参照している場合はエラーになるため，Build thesis を使う．最終論文のPDFは上書きしない．CLI では `python3 tools/project.py chapter --file src/chapters/02-theory.typ`．Windows は `py -3` に置き換える．

### PDFの表示と自動更新

Build thesis と Build chapter はそれぞれの生成先を更新し，成功後に VS Code の既存ウィンドウで開く（code --reuse-window）．VS Code 1.149以降には標準PDFプレビューがあり，更新時の表示位置保持に対応する．古い版では更新するかOSのPDFビューアで確認する．VS Code CLIが利用できなければOSの標準ビューアを使用する．macOSで code が見つからなければ Shell Command: Install 'code' command in PATH を利用できる．PDFタブが選択されていると Build chapter の対象にならないため，先に章のソースタブを選択する．ソースとPDFを左右に分割して使える．エラー時は以前のPDFを残して自動表示しない．watch は別機能であり，この自動表示処理は通常ビルドのみ対象．

### 章ファイルから直接ライブプレビュー

章には `chapter-body` と `chapter-preview(chapter-body)` を用意する．main.typ では `chapter-body` のみ import して配置するため，全文の参考文献とカウンタが重複しない．別の文書の pin を解除し，章ファイルをアクティブにして Typst Preview: の VS Code 内表示を開始する．必要ならプレビュータブを右に移動する．設定では保存時にSVGプレビューを更新するがPDFの自動書き出しは無効（固定CLIと分離）．別の章の参照がある場合は main.typ の全文プレビューを使う．
