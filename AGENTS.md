# AGENTS.md — renew-JGAS

## 基本方針

- このリポジトリは今後の Japanese Generative AI Survey Weekly 編纂の本番リポジトリ。commit / push 可。
- 指揮・調査・実装・検証・commit を直接行う。Co-Worker に委任する場合は Task ツールで `subagent_type: "general"` を使う。
- 旧リポジトリは読み取り専用。変更・commit・push しない:
  - `/home/eariver/git/japanese-generative-ai-survey`
  - `/home/eariver/git/reconstruct-japanese-generative-ai-survey`
- 旧本番の `2026-W35`〜`2026-W43` は旧ラインの過去版。改変・上書きしない。
- Reconstruct の `2026-W34` / `SP-efficient-llm-2026` は閉結済み。Draft 以降を続行・改変しない。

## Human Gate

- 本物の Human Gate は次の2つだけ:
  1. `ARCHITECTURE_REVIEW`
  2. exact-byte `PUBLICATION_PREVIEW`
- 承認・却下・変更要求を捏造、推定、合成データで代用しない。沈黙を承認とみなさない。
- Gate 提示前に、対象 State と Gate 入力を exact commit として保存し、正規ブランチへ push してから提示する。

## 編集・実行ルール

- 正規の CLI・validator・スキーマ・テストを使う。共有 Core は編纂中に書き換えず、必要なら edition-local に記録して別途修復する。
- 証跡機構の追加より、対象号を実際に最後まで通すことを優先する。
- hash / manifest はスクリプトで生成・検証する。手書き・過剰な wrapper・使用しない証跡の重複生成はしない。
- 既存 validator と必要なテストだけを段階に応じて実行する。全テストの重複実行は避ける。
- 外部入力や未取得データが必要なら捏造せず Human に依頼する。
- 旧 Reconstruct の重い運用（100KB超 handoff の全文必須読解、多層独立 review、19GB コピー、`/tmp` 依存）を再現しない。

## Weekly X Source Intake

- Weekly ごとに Grok へ依頼するのではなく、Human が DailyX 用調査結果をリポジトリへ配置する。
- DailyX は Discovery / community signal であり、直接の技術 Evidence authority ではない。必要なものだけを Weekly に読み込み、一次情報で検証する。
- 未配置・不足がある場合は捏造せず Human に確認する。

## 参照

- 初期スナップショットと閉結条件: `CLOSING.md`
- 実運用コマンド: `RUNBOOK.md`
- 旧 AGENTS 履歴: `docs/legacy/AGENTS-reconstruct-4daf304.md`
