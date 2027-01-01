# M62M ｜ 4 ch TTL・3.3 V LVCMOS → NIM

2027-01-01 JST。**製造保留。** KiCadのDRC、未配線、回路図との相違、ERCはいずれも0件。JLCDFMでPCB・SMTのDanger 0件。Warningは計91 → 53件。発注、部品確保、実装工程の承認と実機試験は未実施。

[KiCad一式](pcb/M62M-KiCad.zip) ・ [基板](pcb/copper.png) ・ [A4横](schematics/M62M-A4.pdf) ・ [詳細](schematics/M62M-A4-detail.pdf) ・ [測定点](bench/M62M-test.pdf) ・ [全波解析と収束判定](em/README.md)

## 追補

[測定負荷・保護容量・上蓋・電源面・実装余裕の比較](study/) で1 ns目標への影響を整理。

[電源面とGND測定点の接続を検証した3次元解析](em/linked/)では、1 ns入射に対して受動入力配線の通過後が約1.011 ns。5 GHzまでの周波数別格子収束は未達。[JLCPCB公開仕様と版厚段差の余白](dfm/process.md)ではU2・U3近傍の理想片側余白は最大0.164 mm。問い合わせ・発注なし。

## 製造前に残る判断

1. [警告の内訳・ステンシル・はんだ量](dfm/notes.md)を先に確認する。手付けLEMO周辺45組、電源端子のめっき長穴6か所、挿入口の張り出し2か所が残る。PCB 51件、SMT 2件。[判定表](dfm/checks.csv)。
2. [100 µm分割案を再検査](dfm/stencil-review.md)し、SMT Danger 74件のため不採用。原版の開口を維持し、保護素子の局所80 µm、他100 µmとJ9シールド・J10の実装工程を工場に確認する。未調整100 µmだとeFuse中央端子の設計ペースト量はTI例比133%。工場検討用の別版を原版に自動適用しない。
3. [全波解析](em/README.md)の数値は受動モデル内の値。M62Lの電源面の格子化に問題があり、本版で修正。実装後の結合、電源ノイズ、出力波形は実測が必要。

## M62Lからの変更

- 4層 49.5 × 53 mm、ケース、対称取付穴、端子位置とピッチ、信号線、部品・測定点の位置を維持。試験パッド25点のマスクを片側25 µm拡張。GNDビア位置と電源分岐を調整し、鋭角2、間隔7、マスク露出4、等倍開口25件の警告を解消。[DRC](pcb/parity.rpt) ・ [ERC](schematics/erc.rpt)。
- 31品種すべて照合、実装101点。J10は[DC-044A-20A](https://jlcpcb.com/partdetail/C129006)。[原版Gerber](dfm/M62M-gerber.zip) ・ [BOM](assembly/BOM-review.csv) ・ [CPL](assembly/CPL-review.csv) ・ [手付け](assembly/manual.csv)。在庫情報はM62K時点の履歴。今回は在庫の再照会なし。
- 測定座標80点を再照合。部品位置が同じためケース隙間の概算、SPICE波形と寄生モデルはM62Lからの継承値。新しい全波結果とSPICEの連成値ではない。配置補助JSONは簡略形状。製造原本はKiCadとGerber。

