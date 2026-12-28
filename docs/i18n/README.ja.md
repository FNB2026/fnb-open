# FNB Open（日本語）

[English](../../README.md) | [简体中文](../../README.md#fnb-open-中文) | [繁體中文](./README.zh-Hant.md) | **日本語** | [한국어](./README.ko.md) | [Deutsch](./README.de.md) | [Français](./README.fr.md) | [Español](./README.es.md) | [Русский](./README.ru.md)<br />
[हिन्दी](./README.hi.md) | [မြန်မာဘာသာ](./README.my.md) | [Tiếng Việt](./README.vi.md) | [ภาษาไทย](./README.th.md) | [Bahasa Indonesia](./README.id.md) | [العربية](./README.ar.md) | [فارسی](./README.fa.md) | [עברית](./README.he.md)

FNB は、**ポスト・プラットフォーム AI 時代に向けた、ローカルファーストの関係・記憶オペレーティングシステム**を開発しています。

設計の中心にあるのは、参加者自身が管理する関係、出所をたどれる記憶、そして人が確認・修正できる AI 推論です。

個人の知識を静的なファイルに閉じ込めたり、会話の文脈を不透明なクラウドへ渡したりするのではなく、ローカルの FNB ノードがプライバシーの境界を守りながら、外部 AI エージェントや MCP、CLI、各種クラウドモデルと自分の条件で連携します。

## FNB の原則

- **データの所有者はユーザー**であり、プラットフォームや AI モデルではありません。
- **すべての AI 推論には根拠**を示し、ブラックボックスの関係判断を行いません。
- **すべての関係はユーザーが管理**し、アルゴリズムで定義しません。
- **すべての記憶に出所（Source）**があり、追跡・検証できます。
- **すべての修正履歴を保持**し、いつでも確認・却下・書き換えができます。
- **ローカルファースト、クラウドは任意**です。

## コア概念

| 概念 | 説明 |
|------|------|
| **Flow（いま）** | 日々の出来事が連続して流れるイベントストリーム |
| **Node（つながり）** | 人・実体・計算ユニットなど、流れの中の安定した対象 |
| **Block（記憶）** | 流れから整理された状態・知識・資産の単位 |
| **Memory** | 出所・ライフサイクル・可視性を持つ第一級の記憶オブジェクト |
| **Permission** | 所有権とポリシーに基づく細粒度のアクセス制御 |
| **Correction** | 取り消し・編集に対応したユーザー主導の修正記録 |

## 公開ドキュメントと検証ツール

- [FNB 憲章（English）](../../CONSTITUTION.en.md) · [中文](../../CONSTITUTION.md)
- [FNB 宣言（English）](../../MANIFESTO.en.md) · [中文](../../MANIFESTO.zh-CN.md)
- 公開ダウンロード: [fnbapp.net/#downloads](https://www.fnbapp.net/#downloads)（macOS / Windows / Linux）
- インタラクティブ Web デモ: [fnbapp.net/demo](https://www.fnbapp.net/demo/)
- プレビュー検証記録: [docs/protocol-preview-status.md](../protocol-preview-status.md)
- プロトコル草案 `v0.2`: [specs/v0.2/README.md](../../specs/v0.2/README.md)

## お問い合わせ・ライセンス

- 公式サイト: [www.fnbapp.net](https://www.fnbapp.net/)
- コミュニティ: [GitHub Discussions](https://github.com/FNB2026/fnb-open/discussions) / [Issues](https://github.com/FNB2026/fnb-open/issues)
- セキュリティ報告: `security@fnbapp.net`（[SECURITY.md](../../SECURITY.md)）
- 連絡先: `yao@fnbapp.net`
- ライセンス: ドキュメントは **CC BY-NC-SA 4.0**、プロトコル Schema・適合テスト・ツールは **Apache 2.0**（[LICENSE](../../LICENSE)）
