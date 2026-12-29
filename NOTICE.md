# 出典と帰属

ND712 Mk00 / Mk01 · RadianN_kswg · 2026-12-27

[利用条件](LICENSE.md)と[変更履歴](CHANGES.TXT)を併せて参照してください。

## KiCad ライブラリ

KiCad community / KiCad Libraries contributors による [kicad-symbols](https://gitlab.com/kicad/libraries/kicad-symbols) と [kicad-footprints](https://gitlab.com/kicad/libraries/kicad-footprints) を利用しています。[公式の規約](https://www.kicad.org/libraries/license/)に従い、回路・基板に組み込んだデータと設計からの出力には設計向けの例外を適用しています。

次の単体ファイルは KiCad 由来のライブラリ部品です。ライブラリとして再配布する際は [CC BY-SA 4.0](LICENSES/CC-BY-SA-4.0.txt) と [KiCad Libraries License](LICENSES/KiCad-Libraries.md) を保持してください。後者は公式のシンボルおよびフットプリント両方の同一の許諾文です。

| 収録ファイル | 元データと変更内容 |
|---|---|
| [LTV-851.kicad_sym](hardware/Mk00/NixieDriver_ND712Mk00/LTV-851.kicad_sym) | KiCad Isolator の LTV-817 と同じ図記号を使用し、Mk00 保存済み回路図の LTV-851 の属性、ピン、名前に対応。元の参照名 `LCSC_Optoelectronics.pretty` をプロジェクト内で解決。LTV-817 の電気的互換性を示さない。 |
| [Opto_851.kicad_mod](hardware/Mk01/ND712Mk01/lib/ND.pretty/Opto_851.kicad_mod) | Package_DIP の DIP-4_W7.62mm を元にパッド形状・寸法等を調整。 |
| [Tube_12.kicad_mod](hardware/Mk01/ND712Mk01/lib/ND.pretty/Tube_12.kicad_mod) | Connector_PinSocket_2.54mm の PinSocket_2x06_P2.54mm_Vertical を元にパッドと穴の寸法等を調整。 |

標準ライブラリ一式やメーカー提供の 3D モデルは含みません。Mk01 電源 J1 の [簡易外形](hardware/Mk01/NixiePowerUnit-Mk01/lib/KLDX-0202-AC.wrl) は [Kycon 公称寸法](https://www.kycon.com/Pub_Eng_Draw/KLDX-0202-AC%20%26%20BC.pdf) を基に自作しました。Mk01 駆動 J1〜J7 はレンダリング専用に簡略化した自作形状です。設計では KiCad 標準フットプリントを参照します。画像は KiCad 10.0.9 の表示結果です。Mk00 のモデル参照には `KICAD9_3DMODEL_DIR` を使用します。必要に応じて手元の標準モデルのフォルダを指定してください。

## シルクの書体

モジュール名は患者長ひっく氏の **ヘッドアップデイジー**（x14y24pxHeadUpDaisy Regular）を用いた固定の文字列です。[作者の配布ページと利用規約](https://hicchicc.github.io/00ff/)にある独自ライセンス版の条件を参照しました。シルクには文字列を矩形に変換した図形を収録しています。フォントファイル、汎用グリフ集は含みません。

## 外部ソフトウェアと資料

Arduino-ESP32、BluetoothSerial、Python の sexpdata、KiCad 自体は同梱していません。入手・再配布には各配布元の条件を確認してください。部品の型番・商標は各社に帰属します。回路図の部品資料リンクは参照用で、資料本体は収録していません。
