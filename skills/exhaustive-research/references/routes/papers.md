# 論文

## scholar
- imozuru の `scripts/scholar.py`。OpenAlex（被引用・引用をたどる）、arXiv、Semantic Scholar。
- 大きい PDF：curl で落として `pdftotext -layout`、ingest.py で取り込む（56MB で成功）。

## jp-papers
- CiNii OpenSearch、IPSJ の API、cjig.cn など各国の学会誌。

## author-repos
- 論文が 403・404 のときは、著者の GitHub・個人ページ・発表資料を見る（著者のフォークに実装が残っていた例がある）。

## 状態の記録

新しい行を下に足す。消さない。
- 2026-12-07 author-repos：論文の 403 を著者の GitHub のフォークで補えた
- 2026-12-07 jp-papers：IPSJ・CiNii・OpenAlex の被引用が効いた
