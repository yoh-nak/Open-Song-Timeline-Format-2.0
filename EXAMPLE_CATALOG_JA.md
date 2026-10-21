# OSTF 2.0.0 — サンプル一覧と対象機能

全サンプルは `.ostf` 拡張子のJSONテキストです。`examples/` に格納。

| ファイル | 主な対象 |
|---|---|
| `all-declared-fields-and-extensions.ostf` | Schema標準フィールド全種類と任意拡張を一つの楽曲に同梱 |
| `explicit-no-chord.ostf` | 明示的なN.C. |
| `full-composition-all-layers.ostf` | 楽曲構造、コード、メロディー、歌詞、歌唱情報 |
| `harmony-only.ostf` | harmony only |
| `lyrics-only.ostf` | lyrics only |
| `melody-clip-partial-grouping.ostf` | Melody Clipの一部ノート参照 |
| `melody-only.ostf` | melody only |
| `meter-change.ostf` | 途中拍子変更 |
| `structure-only.ostf` | structure only |
| `tempo-change.ostf` | 途中テンポ変更 |
| `unicode-multilingual-vocal.ostf` | unicode multilingual vocal |
| `unknown-extensions.ostf` | unknown extensions |
| `unresolved-chord-symbol.ostf` | 空のコード名 |
| `valid-partially-grouped-melody.ostf` | valid partially grouped melody |
| `valid-vocal-display-separation.ostf` | valid vocal display separation |
| `vendor-unknown-fields-roundtrip.ostf` | 未知のベンダー拡張、null/false/0/配列/オブジェクト |
| `vocal-display-separation.ostf` | vocal display separation |

標準フィールド出現率: **74 / 74**。

## 使用上の注意
検証成功はJSON Schema・搭載した意味検証器に対する合格を意味し、旧版1.xとの完全互換性または各M4Lソフトの実装保証ではありません。
