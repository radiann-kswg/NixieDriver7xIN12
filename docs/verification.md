# 公開版の検査記録

2026-12-27 · Windows で全4枚を検査し、macOS で Mk01 の2枚を再検査。いずれも保存済みプロジェクトの一時コピーを使用。

[README に戻る](../README.md)

## 判定

| 対象 | ERC エラー / 警告 | DRC エラー / 警告（回路図照合を含む） | 利用範囲 |
|---|---:|---:|---|
| Mk00 駆動 | 2 / 0 | 1 / 20 | 初代設計の記録 |
| Mk00 電源 | 5 / 0 | 0 / 4 | 初代設計の記録 |
| Mk01 駆動 r1 | 0 / 0 | 0 / 0 | 試作設計のレビュー |
| Mk01 電源 r2 | 0 / 0 | 0 / 0 | 試作設計のレビュー |

Mk00 は更新前後を同じライブラリ条件で検査し、指摘内容と件数が一致した。KiCad の版や標準ライブラリの違いで照合結果が変わる場合がある。

- **Mk00 駆動**　U1.5 と GND の電源駆動元が不明。基板上端で線分の終点 (194, 53.012072) と円弧の始点 (194, 53) が一致しない。ライブラリとのフットプリント差異10件、回路図とのフットプリント差異10件。README の画像用コピーだけで終点を (194, 53) mm とした。公開 PCB と検査にこの補正は含まない。
- **Mk00 電源**　U1 の入力と GND の電源駆動元が不明、J1.3 未接続、レギュレータ出力間の競合2件。フットプリントのライブラリ差異4件。旧回路の修正は今回の対象外。
- **Mk01**　両基板とも未配線・回路図との不一致は0件。検査での個別 DRC 除外は4基板とも0件。全基板で既定の無視項目は ERC 4種類、DRC 7種類。検査結果を良く見せるためのルール変更は行っていない。

<details>
<summary>KiCad が報告した無視項目</summary>

ERC　`single_global_label`、`four_way_junction`、`simulation_model_issue`、`footprint_filter`

DRC　`missing_courtyard`、`track_not_centered_on_via`、`tuning_profile_track_geometries`、`footprint_filters_mismatch`、`pth_inside_courtyard`、`npth_inside_courtyard`、`footprint_type_mismatch`

</details>

## Mk00 の差分確認

- 初代の回路図・プロジェクト設定はバイト単位で一致した。基板の S 式から表シルクの基板直下の文字と矩形を除くと、すべての要素が一致した。
- 更新前後のネットリストを参照番号・ピン番号・ネット名で比較した。駆動149点、電源25点が一致した。
- 両基板とも比較用に Gerber 9層とドリルを出力した。生成日時を除き、表裏の銅箔・マスク・ペースト、裏シルク、外形、ドリルの9出力が一致した。変化は表シルクだけ。比較用出力は配布しない。

## Mk01 の独立照合

駆動 r1 と電源 r2 を Windows（KiCad 10.0.9）と macOS（Apple Silicon、KiCad 10.0.3）で別々に検査した。両環境とも両基板の ERC・DRC のエラーと警告、未配線、回路図との不一致はすべて0件だった。macOS での再検査の対象は Mk01 の2枚。Mk00 の指摘は上表に残している。

| 基板 | 表面実装 | 手はんだ | 表面のペースト開口 |
|---|---:|---:|---:|
| [駆動 r1](../hardware/Mk01/ND712Mk01/BOARD.md) | 46点 | 23点 | 92か所 |
| [電源 r2](../hardware/Mk01/NixiePowerUnit-Mk01/BOARD.md) | 22点 | 10点 | 48か所 |

- 共有した原本の設計・検査資料・製造候補など44ファイルを SHA-256 で照合した。この件数には公開対象外の製造データも含む。公開版では KiCad の設計ファイル17点と電源の部品面画像が検査対象と一致し、部品表は基板1枚分の8列が一致した。駆動基板の公開画像は透過背景で別途レンダリングしており、原本の画像とは寸法と部品モデルの表示が異なる。
- 初回の一時設定では標準ライブラリ表がなく、ERC と DRC のそれぞれで駆動58件、電源36件の警告が出た。インストールに付属する標準表を一時設定に読み込んで再検査した。判定ルールと基板データは変更していない。
- 両環境で J1 の向きをそろえて比較し、Mk00 と Mk01 の長穴3個の位置・向き・寸法の一致を確認した。差込面は Mk00 の上辺から 2.8 mm、Mk01 の左辺から 0.7 mm 内側にある。実物の型番や筐体との干渉は未確認。
- EMC 自動解析で GND 参照面の欠落を示すエラーが3件あった。原本の調査では欠落点はすべて配線自身の穴パッド内に収まった。Mac 側では EMC と SPICE の再解析は行っていない。EMC と発熱の実測は両環境とも対象外。

## 手元で再確認する

KiCad 10 の標準ライブラリを用意し、作業用コピーのリポジトリ直下で実行する。以下は PowerShell の例。`kicad-cli` と、`sexpdata` が使える Python を指定する。Python の assert を使うため最適化オプションは付けない。

```powershell
$dst = New-Item -ItemType Directory -Path (Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid()))
foreach ($project in Get-ChildItem hardware -Filter *.kicad_pro -Recurse) {
    $name = $project.BaseName
    $base = Join-Path $project.DirectoryName $name
    kicad-cli sch erc --severity-all --format json -o "$dst/$name-erc.json" "$base.kicad_sch"
    kicad-cli pcb drc --schematic-parity --severity-all --format json -o "$dst/$name-drc.json" "$base.kicad_pcb"
    kicad-cli sch export netlist --format kicadsexpr -o "$dst/$name.net" "$base.kicad_sch"
}
python tests/check_nets.py "$dst/ND712Mk01.net" "$dst/NixiePowerUnit-Mk01.net" "$dst/NixieDriver_ND712Mk00.net"
```

[接続テスト](../tests/check_nets.py)は Mk00 と Mk01 の桁・BCD・小数点の順、7桁 × 12端子、Mk01 の駆動 IC と保護回路の接続を検査する。[Arduino 模擬テスト](../Arduino/check.cpp)は C++11 以降でコンパイルし、PC 上で GPIO の出力順、桁重複、消灯期間、小数点、コマンドを確認できる。スケッチの想定は ESP32-WROOM-32 / Arduino-ESP32 2.0.17。

## 実機が必要な確認

導通・絶縁、コネクタと既設ハーネスの耐圧・誤接続対策、昇圧器の端子・無負荷時電圧、遮断・放電、温度、点灯電流、残光、小数点、EMC はこの検査で保証できない。外部電源を切っても電荷が残り得るため、経過時間や消灯だけで無電圧と判断しない。[蓄積エネルギーと無電圧確認の参考資料](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.333)を参照。

## 電源 J1 の再照合

[長穴の照合スクリプト](../tests/check_jack.py)を KiCad 同梱 Python で実行する。部品面の長穴、F.Fab の外形、基板端からの距離を確認する。実装品の型番や電気的な嵌合は判定しない。

    python tests/check_jack.py hardware/Mk00/NixiePowerUnit/NixiePowerUnit.kicad_pcb hardware/Mk01/NixiePowerUnit-Mk01/NixiePowerUnit-Mk01.kicad_pcb
