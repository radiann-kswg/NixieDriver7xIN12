# 公開版の検査記録

2026-12-27 · KiCad CLI 10.0.9 · 保存済みプロジェクトの一時コピーで検査

[README に戻る](../README.md)

## 判定

| 対象 | ERC エラー / 警告 | DRC エラー / 警告（回路図照合を含む） | 利用範囲 |
|---|---:|---:|---|
| Mk00 駆動 | 2 / 0 | 1 / 20 | 初代設計の記録 |
| Mk00 電源 | 5 / 0 | 0 / 4 | 初代設計の記録 |
| Mk01 駆動 | 0 / 0 | 0 / 0 | 試作設計のレビュー |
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
- Mk01 電源 r2 の J1 は Mk00 電源と同じ長穴3個の寸法、位置、向きを照合。表面実装22点、手はんだ10点。自動 EMC 解析の3件のエラーは GND 参照面の指摘で、抽出された欠落点はすべて配線自身の穴パッド内。EMC の実測・熱検証は未実施。
- Mk01 は設計原本と公開コピーの回路図、基板、設定、ルール、ライブラリをバイト単位で照合した。部品表は1枚分の部品データに絞った。

## 手元で再確認する

KiCad 10 の標準ライブラリを用意し、作業用コピーのリポジトリ直下で実行する。以下は PowerShell の例。`kicad-cli` と、`sexpdata` が使える Python を指定する。Python の assert を使うため最適化オプションは付けない。

```powershell
$dst = New-Item -ItemType Directory -Path (Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid()))
foreach ($project in Get-ChildItem hardware -Filter *.kicad_pro -Recurse) {
    $name = $project.BaseName
    $base = Join-Path $project.DirectoryName $name
    kicad-cli sch erc --format json -o "$dst/$name-erc.json" "$base.kicad_sch"
    kicad-cli pcb drc --schematic-parity --format json -o "$dst/$name-drc.json" "$base.kicad_pcb"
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
