# exhaustive-research

努力調査のための Claude Code のスキル。調べものを表層で止めず、経路を尽くすまで「無い」と書かせず、既知の割合で止めどきを決める。

- スキルの本体：`skills/exhaustive-research/SKILL.md`
- 経路の目録：`skills/exhaustive-research/references/routes/`（調査の終わりに `route_ledger.py harvest --apply --commit` が状態を日付つきで書き足す）
- 道具：`skills/exhaustive-research/scripts/`

## 入れ方

```bash
ln -s <このリポジトリ>/skills/exhaustive-research ~/.claude/skills/exhaustive-research
```

Windows では、symlink の権限が無ければジャンクションで張る（PowerShell）：

```powershell
New-Item -ItemType Junction -Path "$HOME\.claude\skills\exhaustive-research" -Target "<このリポジトリ>\skills\exhaustive-research"
```

## 段

| 段 | 止めどき |
|---|---|
| low（既定） | 種類ごとの core の経路を尽くす（1 周） |
| med | 担当の過半で既知 6 割を 2 周続けて |
| high | 担当の過半で既知 8 割を 2 周続けて、かつ残りの一覧が空 |

## 書き足しの決まり

- 既存の経路の状態（効いた・塞がった・条件）は、調査の終わりに自動で書き足して push する。
- 新しい経路を必須の表に足すこと、core への昇格、表から外すことは、利用者の承認を受けてから行う。
