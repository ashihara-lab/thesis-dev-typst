# GitHub Templateから執筆を始める

Gitで原稿の履歴を管理する場合や，GitHub連携のAI・共同編集を利用する場合の任意の導入経路である．ローカルの執筆環境はZIP配布版と同じであり，専用Setup/Openランチャーを使う．GitHubアカウントやGitはZIP経路には不要．

## 1. 自分のリポジトリを作る

1. [研究室テンプレート](https://github.com/ashihara-lab/thesis-dev-typst) を開く．テンプレート公開後，Use this template → Create a new repository を選ぶ．
2. Ownerを自分のアカウントまたは許可された組織に設定し，任意のリポジトリ名（例：thesis）を入力する．
3. Visibilityは **Private** を選ぶ．Include all branches は選択せず，既定ブランチだけを使用する．
4. Create repository を押す．Forkではなく独立したリポジトリを作る．未公開原稿を追加する前に，公開範囲とアクセス権を確認する．

Use this template がまだ表示されない場合は，テンプレート設定・公開準備が未完了である．この場合はReleaseのZIP経路を利用する．

## 2. ローカルに取得する

GitHub Desktopを利用する場合は，自分のPrivateリポジトリの Code から Open with GitHub Desktop を選択し，Cloneする．既にGitを利用できる場合は Code のURLを使って git clone してもよい．認証はGitHub Desktopまたは通常のGitの仕組みに任せる．本環境はGitを自動インストールせず，認証情報も管理しない．

GitHubのDownload ZIPでもローカル執筆は可能だが，そのままではGitの履歴やリモートとの同期がないため，履歴管理を目的とする場合はcloneする．

## 3. 共通のSetupを実行する

cloneしたフォルダーでOS別のSetupを実行する．

- macOS: Setup-macOS.command（[警告への対応](setup-macos.md)）
- Windows: Setup-Windows.cmd（[Windowsの手順](setup-windows.md)）
- Linux: bash tools/portable-bootstrap.sh

初回セットアップ後はOpenを使う．章のライブプレビューとBuildの操作はZIP版と同一．専用VS CodeはシステムGitに依存させないためGit統合を既定で無効化している．コミット・push・pullはGitHub Desktopまたは外部Gitで行う．

## 4. 日常の執筆と同期

原稿を保存し，変更内容を確認してコミットする．GitHubに反映する場合はpushする．別の端末で変更した場合はpullしてから編集する．生成PDF（build/），取得ツール（.tools/），フォント（fonts/）は.gitignoreで除外されている．個人情報・研究データ・認証情報は別途確認し，必要のないものをコミットしない．

専用のPrivateリポジトリは作成時点の既定ブランチのスナップショットであり，研究室テンプレートの更新は自動反映されない．他のAI・共同編集者にアクセスを許可する場合は，研究室の情報管理方針と対象データの公開可否を確認する．開発用CIは研究室の正規リポジトリを対象とし，学生の通常の執筆には不要である．学生用の手動CIも，ログに原稿内容が含まれる可能性があるため必要な場合に限り使用する．

## 検証状況

共通のSetup/Openとビルド環境は既存の配布経路で検証している．GitHub Templateからのリポジトリ作成・clone・同期の一連の受入試験は別途実施する．
