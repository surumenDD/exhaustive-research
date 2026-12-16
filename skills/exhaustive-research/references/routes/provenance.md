# エージェント製かを確かめる

本人が開示しないエージェント製も、痕跡から拾える。痕跡は「確かめた」と「推定」を分けて書く。

## coauthor：コミットの共著
- clone して `git log --format=%B | grep -ci 'co-authored-by: claude'`。印：`Generated with Claude Code`・`noreply@anthropic.com`・`codex/` のブランチ・`cursoragent`。
- 数（例：412/433 コミット）と該当の行を抜粋して示す。

## build-traces：ビルドに残った痕跡
- `python -X utf8 -I scripts/webscan.py <ids.txt> <out.jsonl>`（ids.txt は「ID URL」の行。1 本ずつ jsonl に書き、再開できる）。
- Unity：ScriptingAssemblies.json の MCP のランタイム（`Unity.AI.MCP.Runtime`・`MCPForUnity.Runtime`・`com.IvanMurzak.Unity.MCP`・`ClaudeCodeConfigurator`）。
- RPGツクール MZ：プラグインの `* @author Codex`・`ChatGPT`・`Antigravity`・`Gemini`。
- HTML・JS：CLAUDE.md の参照、`<meta name="claude:...">`、credits、`.claude/rules`。
- Ren'Py の game.zip の AGENTS.md、Godot の pck の opencode.json・.claude/・addons/godot_mcp。
- TypeScript を esbuild でまとめた JS は `// src/<File>.ts` の注記で部品が分かる。

## store-disclosure：ストアの開示欄
- itch の AI Disclosure、Steam の AI 生成コンテンツの開示、DLsite の「AI一部利用」、BOOTH の説明文、FANZA の作品コメント（games.md・doujin.md）。

## blame
- GitHub の GraphQL の blame で、値の行ごとに Claude のコミットか人かを割り当てる。

## 状態の記録

新しい行を下に足す。消さない。
- 2026-12-09 build-traces：最も効いた新しい経路。本人が開示しないエージェント製を拾えた
- 2026-12-10 build-traces：`Unity.AI.Assistant.Editor`・`Unity.AI.Assistant.Bridge.Editor` はエンジンの内部の名簿の文字列で、痕跡ではない（webscan.py から外した）
