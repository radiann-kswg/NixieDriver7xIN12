# ND712　IN-12B 7桁ニキシー管ドライバ

ニキシー管を7本並べ、BCD と桁選択で時分割表示するモジュールです。Mk00 と Mk01 の駆動基板、各版の独立した電源基板を KiCad で開けます。

> **高電圧注意**　Mk00 は記録用、Mk01 は実機検証前の設計です。発注・通電用の確定版ではありません。Mk01 の制御側と高圧側は GND 共通です。電源の JP1 は開放し、シルクの「180 V」を設定値に使わないでください。

| Mk00　初代・シルク更新版 | Mk01　7連ソケット対応版 |
|:---:|:---:|
| [![Mk00 駆動基板の部品面。右に 1×12 の端子を7列配置](docs/images/Mk00-driver.png)](docs/images/Mk00-driver.png) | [![Mk01 駆動基板の部品面。右に 2×6 の端子を7列配置](docs/images/Mk01-driver.png)](docs/images/Mk01-driver.png) |
| [ND712(Mk.00) 駆動基板](hardware/Mk00/NixieDriver_ND712Mk00/BOARD.md) · 2層 | [ND712(Mk.01) 駆動基板](hardware/Mk01/ND712Mk01/BOARD.md) · 4層 · 82 × 128 mm |
| [![Mk00 電源基板の部品面。横置きのレギュレータと DC ジャック用端子](docs/images/Mk00-power.png)](docs/images/Mk00-power.png) | [![Mk01 電源基板の部品面。左に低圧入力、右に高圧端子](docs/images/Mk01-power.png)](docs/images/Mk01-power.png) |
| [NixiePowerUnit Mk00](hardware/Mk00/NixiePowerUnit/BOARD.md) · 2層 | [NixiePowerUnit Mk01](hardware/Mk01/NixiePowerUnit-Mk01/BOARD.md) · 2層 · 72 × 58 mm |

画像を選ぶと拡大できます。いずれも KiCad による部品面のレンダリングで、縮尺は異なります。Mk01 の J1〜J7 は画像用の簡易モデルです。3D モデルがない部品はパッドのみ表示しています。Mk00 駆動基板は画像作成用の一時コピーだけで外形の隙間を閉じました。[設計データとの差と検査結果](docs/verification.md)を参照してください。

## 版を選ぶ

**Mk00** は初代の配線を調べるための保存版です。表面の銘板と署名を Mk01 に合わせました。回路図、配線、部品位置、取付穴、外形は初代のままです。電源出力の接続や外形などに既存の指摘があります。

**Mk01** は駆動 r2 と別電源 r2 の組です。電源 J1 は Mk00 と同じ3つの長穴を使う DC ジャックです。12 V・1.0 A アダプター、外径 5.5／内径 2.1 mm、センタープラスを想定しています。[ジャックの外形・端子と未確認事項](hardware/Mk01/NixiePowerUnit-Mk01/BOARD.md)を参照してください。

駆動基板は7桁の金属枠付きソケットをハーネスで接続する構成です。J1〜J7 は Mk00 の 1×12、Mk01 駆動 r1 の 2.54 mm ピッチ 2×6 を経て、駆動 r2 で Molex Micro-Fit 3.0 の 3.00 mm ピッチ 2×6 に変更しました。数字・陽極・小数点の端子番号、J9 の桁選択順と J10 の BCD・小数点の順を維持しています。**旧版の電源ハーネスは流用できません。** 駆動 IC は U1 に K155ID1 または SN74141N の一方を使う設計です。U10 は ULN2803A、U11 は SN74HCT125N です。

## 設計を読む

1. このリポジトリをフォルダごと取得し、KiCad 10 で次のプロジェクトを開きます。現行の駆動 r2 と電源 r2 は Windows の KiCad 10.0.9 で検査しました。macOS の 10.0.3 による照合は旧駆動 r1 と電源 r2 が対象です。両環境とも標準ライブラリを使用しています。Mk00 は KiCad 9 形式なので、変換して保存する場合はコピーを使ってください。
2. 回路図と PCB を同じプロジェクトから開きます。Mk01 の駆動回路は階層シート [ND712Drive](hardware/Mk01/ND712Mk01/ND712Drive.kicad_sch) にあります。
3. Mk01 は両環境で ERC・DRC のエラーと警告、未配線、回路図との不一致がすべて0件でした。[検査記録と再確認の手順](docs/verification.md)で、残っている指摘と実機での確認項目を確認してください。

| 版 | 駆動基板 | 電源基板 |
|---|---|---|
| Mk00 | [KiCad プロジェクト](hardware/Mk00/NixieDriver_ND712Mk00/NixieDriver_ND712Mk00.kicad_pro) | [KiCad プロジェクト](hardware/Mk00/NixiePowerUnit/NixiePowerUnit.kicad_pro) |
| Mk01 | [KiCad プロジェクト](hardware/Mk01/ND712Mk01/ND712Mk01.kicad_pro) · [部品表](hardware/Mk01/ND712Mk01/BOM.csv) | [KiCad プロジェクト](hardware/Mk01/NixiePowerUnit-Mk01/NixiePowerUnit-Mk01.kicad_pro) · [部品表](hardware/Mk01/NixiePowerUnit-Mk01/BOM.csv) |

[Mk01 電線側部品表](hardware/Mk01/ND712Mk01/Harness-BOM.csv) は全極使用を想定しています。駆動 r1 の 2.54 mm ハーネスは流用できません。基板部品表の数量は1枚分です。`Top-SMD` は表面実装、`Hand` は手はんだ想定です。部品表は構成の確認用で、在庫や発注可否を示すものではありません。外付け昇圧器、管、ソケット、配線材は別途検討が必要です。

[Mk01 の対象版と高圧経路のレビュー](docs/review-r2.md)　現行は駆動 r2（Micro-Fit 3.0）＋別電源 r2 です。旧駆動 r1 は履歴用です。両基板の識別用ハッシュと未確認の電圧・絶縁条件を掲載しています。

[Mk01 試験計画](docs/bench-r2.md)　圧着・絶縁・高圧動作時の EMC は未測定です。特に管側の数字陰極配線と GND の間隔は別途評価が必要です。

## 表示制御

[ESP32 用 Arduino スケッチ](Arduino/ND712Mk01/ND712Mk01.ino)と[走査処理](Arduino/ND712Mk01/ND712.h)を収録しています。Mk00 の GPIO 割当、操作コマンド、Bluetooth 名 `ND712mk00` を引き継いでいます。コードの互換範囲は信号と操作です。個別の電気条件や点灯動作は未検証です。

## 利用条件

自作設計は **CERN-OHL-P-2.0**、自作コードは **MIT**、自作の解説・画像は **CC BY 4.0** です。[ライセンスの適用範囲](LICENSE.md)・[KiCad 部品と書体の出典](NOTICE.md)・[変更履歴](CHANGES.TXT)を参照してください。
