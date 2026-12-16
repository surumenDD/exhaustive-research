# コード（GitHub ほか）

## gh-repos
- `gh search repos "<語>"`、`gh api search/repositories?q=…`、GitHub topics。
- 認証なしの `api.github.com/search/repositories` は短時間に続けると 403（7 秒以上あける）。gh は認証つきで速い。
- **gh は利用者の認証で非公開のリポジトリも返す**。`gh api repos/<r> --jq .private` が true のものは報告に載せない。

## gh-commits：エージェントの印でコミットを引く
- `gh search commits` で「印×語」。印：`Co-Authored-By: Claude`・`Generated with Claude Code`・`noreply@anthropic.com`・`codex/` のブランチ・`cursoragent` など。
- 二次の回数制限に当たったら、語を分けて間隔を広げる。

## gh-code
- `gh search code`（認証が要る）。出たリポジトリを gh-graphql でまとめて調べる。

## gh-graphql：一括
- GraphQL でリポジトリを一括し、直近 100 コミットの著者・本文の共著を数える。

## gh-clone：コードを読む
- `git clone --filter=blob:none`。`git log --format=%B | grep -ci 'co-authored-by: claude'` で数を確かめる。
- 主張は「ファイル名:行」で示す。該当の行を抜粋の md にして取り込む。
- README がルートに無いことがある。raw の README が 404 なら `api.github.com/repos/<r>` で default_branch、`git/trees/<branch>?recursive=1` で一覧。

## gh-issues
- `gh search issues`、Discussions（GraphQL）、Gist。

## gh-forks
- フォークの compare（`repos/<fork>/compare/<base>...<head>`）で、利用者の手入れの量を数える。

## sourcegraph
- `sourcegraph.com/.api/search/stream?q=`。gh の code 検索に出ないファイルが出る。匿名は 429 になりやすい。

## grep-app
- grep.app の API。

## gitlab
- GitLab の API（429 に注意）。

## gitgud
- gitgud.io は成人向けの改造・文字ゲームのリポジトリが多い。全プロジェクトの一覧を総当たりできる。

## hf-spaces
- Hugging Face Spaces の検索。

## registries
- npm・PyPI（検索ページは塞がる、JSON API は通る）・crates.io・Godot Asset Library・unpkg（npm のソース）。

## software-heritage
- Software Heritage の保存（消えたリポジトリ）。

## 状態の記録

新しい行を下に足す。消さない。
- 2026-12-07 gh-commits：最も効いた経路の一つ。共著の数で「エージェント製か」を確かめられた（例：412/433 コミット）
- 2026-12-07 sourcegraph・grep-app：効いた（gh の code 検索に出ないファイル）
- 2026-12-07 gitgud：効いた（全 3,600 プロジェクトの総当たり）
- 2026-12-07 Codeberg：検索を拒否（2026-07-23 に LLM 製のプロジェクトを禁じる決議）。Gitee は匿名で塞がっている
- 2026-12-09 sourcegraph：匿名の 429 が解けない。git.disroot.org は Anubis、sr.ht は 418
