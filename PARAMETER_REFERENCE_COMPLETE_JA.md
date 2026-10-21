# OSTF 2.0.0 — 全フィールド・パラメーターマニュアル

正式版JSON Schema `schema/ostf-2.0.schema.json` から全プロパティを自動抽出したフィールド一覧です。**v2.0.0に定義されたフィールドは漏れなく掲載**しています。

## 準拠判定の原則

- `format="OSTF"`, `version="2.0.0"`, `ppq=960`。時間値は原則として960 ticks/quarter note。
- Schemaの構造検証に加えて意味検証が必要です。`python validators/validate.py examples/*.ostf` と `node validators/validate.js examples/*.ostf` を参照。
- 必須は**そのオブジェクトが存在するとき**必須。任意配列を省略するとその内部の項目も不要。
- JSON Schemaは`additionalProperties: true`を採用する場所があります。追加キーはベンダー拡張であり、本表の標準項目ではありません。
- 未編集の既知レイヤー、未知の追加フィールド、`0`/`false`/`null`/`[]`/`{}`は通常保存で保持。
- `N.C.`（明示的No Chord）、空のコード記号（未設定）、コードイベントなし、は異なる。
- Lyricsの文字offsetはUnicodeコードポイント基準。ユーザー可視文字（書記素クラスタ）の途中で切らない。
- `LICENSE.md`のライセンス区分に従うこと。

## Schema定義プロパティ全74項目

| JSONパス | 必須 | 型 | 制約 |
|---|---|---|---|
| `/format` | YES | `const OSTF` | const="OSTF" |
| `/version` | YES | `const 2.0.0` | const="2.0.0" |
| `/ppq` | YES | `const 960` | const=960 |
| `/song` | YES | `object` | — |
| `/song/title` | NO | `string` | — |
| `/song/artist` | NO | `string` | — |
| `/song/key` | NO | `string` | — |
| `/timeline` | YES | `object` | — |
| `/timeline/sections` | YES | `array` | — |
| `/timeline/sections[]/id` | YES | `string` | minLength=1 |
| `/timeline/sections[]/start` | YES | `integer` | minimum=0 |
| `/timeline/sections[]/duration` | YES | `integer` | minimum=1 |
| `/timeline/sections[]/name` | YES | `string` | — |
| `/timeline/meterChanges` | YES | `array` | — |
| `/timeline/meterChanges[]/at` | YES | `integer` | minimum=0 |
| `/timeline/meterChanges[]/numerator` | YES | `integer` | minimum=1 |
| `/timeline/meterChanges[]/denominator` | YES | `integer` | enum=[1, 2, 4, 8, 16, 32, 64] |
| `/timeline/tempoChanges` | YES | `array` | — |
| `/timeline/tempoChanges[]/at` | YES | `integer` | minimum=0 |
| `/timeline/tempoChanges[]/bpm` | YES | `number` | exclusiveMinimum=0 |
| `/harmony` | YES | `array` | — |
| `/harmony[]/id` | YES | `string` | minLength=1 |
| `/harmony[]/start` | YES | `integer` | minimum=0 |
| `/harmony[]/duration` | YES | `integer` | minimum=1 |
| `/harmony[]/symbol` | YES | `string` | — |
| `/harmony[]/noteProfile` | NO | `array` | — |
| `/melodies` | YES | `array` | — |
| `/melodies[]/id` | YES | `string` | minLength=1 |
| `/melodies[]/name` | NO | `string` | — |
| `/melodies[]/role` | YES | `any` | enum=["vocal-main", "vocal-other", "instrumental"] |
| `/melodies[]/notes` | YES | `array` | — |
| `/melodies[]/notes[]/id` | YES | `string` | minLength=1 |
| `/melodies[]/notes[]/start` | YES | `integer` | minimum=0 |
| `/melodies[]/notes[]/duration` | YES | `integer` | minimum=1 |
| `/melodies[]/notes[]/pitch` | YES | `integer` | minimum=0; maximum=127 |
| `/melodies[]/clips` | NO | `array` | — |
| `/melodies[]/clips[]/id` | YES | `string` | minLength=1 |
| `/melodies[]/clips[]/start` | YES | `integer` | minimum=0 |
| `/melodies[]/clips[]/duration` | YES | `integer` | minimum=1 |
| `/melodies[]/clips[]/noteIds` | YES | `array` | — |
| `/lyrics` | YES | `object` | — |
| `/lyrics/documents` | YES | `array` | — |
| `/lyrics/documents[]/id` | YES | `string` | minLength=1 |
| `/lyrics/documents[]/text` | YES | `string` | — |
| `/lyrics/documents[]/vocalText` | NO | `string` | — |
| `/lyrics/phrases` | YES | `array` | — |
| `/lyrics/phrases[]/id` | YES | `string` | minLength=1 |
| `/lyrics/phrases[]/documentId` | YES | `string` | minLength=1 |
| `/lyrics/phrases[]/startOffset` | YES | `integer` | minimum=0 |
| `/lyrics/phrases[]/endOffset` | YES | `integer` | minimum=0 |
| `/lyrics/phrases[]/start` | NO | `integer` | minimum=0 |
| `/lyrics/phrases[]/duration` | NO | `integer` | minimum=1 |
| `/lyrics/units` | YES | `array` | — |
| `/lyrics/units[]/id` | YES | `string` | minLength=1 |
| `/lyrics/units[]/phraseId` | YES | `string` | minLength=1 |
| `/lyrics/units[]/startOffset` | YES | `integer` | minimum=0 |
| `/lyrics/units[]/endOffset` | YES | `integer` | minimum=0 |
| `/lyrics/units[]/text` | YES | `string` | — |
| `/lyrics/units[]/reading` | NO | `string` | — |
| `/lyrics/alignments` | YES | `array` | — |
| `/lyrics/alignments[]/id` | YES | `string` | minLength=1 |
| `/lyrics/alignments[]/unitId` | YES | `string` | minLength=1 |
| `/lyrics/alignments[]/noteIds` | YES | `array` | minItems=1 |
| `/lyrics/vocalUnits` | NO | `array` | — |
| `/lyrics/vocalUnits[]/id` | YES | `string` | minLength=1 |
| `/lyrics/vocalUnits[]/language` | YES | `string` | minLength=2; maxLength=128; pattern="^(?:[A-Za-z]{2,3}(?:-[A-Za-z]{4})?(?:-(?:[A-Za-z]{2}\|[0-9]{3}))?(?:-[A-Za-z0-9]{5,8}\|-[0-9][A-Za-z0-9]{3})*\|und\|mul)(?:-x(?:-[A-Za-z0-9]{1,8})+)?$" |
| `/lyrics/vocalUnits[]/text` | NO | `string` | — |
| `/lyrics/vocalUnits[]/pronunciation` | NO | `string` | — |
| `/lyrics/vocalUnits[]/assignments` | NO | `array` | — |
| `/lyrics/vocalUnits[]/assignments[]/index` | YES | `integer` | minimum=0 |
| `/lyrics/vocalUnits[]/assignments[]/noteIds` | YES | `array` | minItems=1 |
| `/lyrics/vocalUnits[]/unitId` | YES | `string` | minLength=1 |
| `/lyrics/vocalUnits[]/vocalText` | NO | `string` | minLength=1 |
| `/lyrics/vocalUnits[]/syllables` | YES | `array` | minItems=1 |

## 領域別の意味

### Song
`song`: 表題・作曲者/アーティスト・キーの基本情報。`title`、`artist`、`key`はいずれも任意。追加情報はベンダー拡張です。

### Timeline
`sections`はID付き構成区間、`meterChanges`は拍子変更点、`tempoChanges`はテンポ変更点です。`start`/`at`/`duration`はTick単位。拍子の分母にはSchema上の列挙値制限があります。変更点の整列、区間境界、重複・参照の整合性は意味検証で確認します。

### Harmony
コードイベントにはID・開始位置・長さ・記号が必須です。`noteProfile`は任意のMIDI pitch番号の配列です。`N.C.`には非空のNote Profileを指定しません。

### Melodies
`melodies`は旋律ラインの配列。`notes`はピッチとタイミングを持つ実データ、`clips`は任意の参照グループであり、ノートの唯一の所有元ではありません。`clips[].noteIds`はノートIDの参照。

### Lyrics
`documents`には表示用歌詞本文、`phrases`には文書中の文字範囲、`units`には歌詞単位、`alignments`にはノート参照を配置します。`vocalUnits`は任意の発音/歌唱関連情報です。表示歌詞と発声用テキストを混同しません。

### 拡張キー
最上位の`extensions`やベンダー名を持つ任意の追加キーは、Schemaが許す未知の情報です。共通仕様における必須パラメーターではありません。通常保存時に削除しないこと。

## 例示コマンド
```bash
python -m pip install jsonschema
python validators/validate.py examples/*.ostf
node validators/validate.js examples/*.ostf
```

## 網羅性の範囲と注意
本マニュアルはSchema内で明示定義された全プロパティを列挙します。無制限に許可される拡張キーの**全パターン**や無限に存在する組み合わせを有限サンプルで網羅することはできません。`examples/`は各標準領域・任意パラメーター・代表的境界条件の具体例であり、全ての値組み合わせを保証するテストスイートではありません。

現在のサンプル集合で未出現の定義フィールド数: **0**。
