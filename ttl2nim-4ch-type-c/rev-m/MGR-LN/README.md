# MGR-LN ｜ USB-C給電と低ノイズ化

[USB-C＋DC 5.5 × 2.1 mmの機構案 M58](../case/M58/) ｜ 電源側延長と端子配置の検討用。以下はUSB-C単独版。

**試作候補**　[MGR-TP](../MGR/)から電源系のコンデンサを変更。基板外形、配線、4層構成、入力・出力信号経路、[9測定点](../MGR/bench/)、MG57ケースを維持した。USB-Cは5 V専用。DC入力と高速トリガーを兼用する。

[回路図PDF](schematics/circuit.pdf) ・ [KiCad回路図一式](schematics/MGR-LN-schematic.zip) ・ [基板](pcb/ttl2nim-mgr.kicad_pcb) ・ [部品表](assembly/parts.csv) ・ [BOM](assembly/BOM-MGR-LN-DRAFT.csv) ・ [CPL](assembly/CPL-MGR-LN-DRAFT.csv) ・ [手付け](assembly/manual.csv)

## 電源経路

- USB-C → D10保護・D1逆流阻止 → C9とR51のダンピング枝 → U2ソフトスタート。U2より手前の容量とCTのC10は維持。
- U2出力からR10∥R50の5 ΩとC8の10 µFでVUSBを平滑化。R6・C5とR7・C6で比較器とアンプにそれぞれ1 Ω・10 µFの第2段を置く。各IC脇の100 nFを維持。単独段の公称遮断周波数は約3.18 kHz、15.9 kHz。相互負荷を含む値は下表参照。
- 別枝のR5∥R9とC1で5 Ω・10 µF。負電源の[LM2776](https://www.ti.com/product/LM2776)の出力C3は10 µF。R8とC7で1 Ω・10 µF。C1、C3、C5～8を[Samsung 0603 10 µF X5R](https://jlcpcb.com/partdetail/C96446)に統一。
- 分圧点のC4は[0603 10 nF](https://jlcpcb.com/partdetail/C57112)。各chの1 nFと合計14 nF。20 kΩ∥10 kΩで時定数93.3 µs、約1.71 kHz。起動時のしきい値安定に時間を要する。

## 解析による比較

[周波数応答](spice/transfer.csv)はUSB端子で100 mVpp、バルク実効容量50%、D1微分抵抗0.1 Ωの例。各欄は旧TP → LN、単位mVpp。

|周波数|比較器VCMP|アンプVAMP|しきい値VREF|
|---|---:|---:|---:|
|100 Hz|99.94 → 99.83|99.94 → 99.83|33.31 → 33.22|
|1 kHz|96.26 → 87.53|96.26 → 87.53|31.40 → 25.17|
|10 kHz|34.26 → 17.78|34.27 → 17.78|4.921 → 0.996|
|100 kHz|3.187 → 1.203|3.187 → 1.203|0.05066 → 0.00684|
|1 MHz|0.0763 → 0.0315|0.0763 → 0.0315|0.000121 → 0.000018|
|2 MHz|0.0281 → 0.0206|0.0281 → 0.0206|0.000022 → 0.000006|

- [ケーブル込みのピーク](spice/peaks.csv)は10 Hz～10 MHzの走査で1倍以下。実効容量25%では100 kHzのVCMPは2.97 mVppまで増える。50%条件の5 MHzではVCMPが19.4から23.0 µVppへやや増える。100 Hzの変動はほぼ通過する。低周波の安定度は給電元に依存する。
- [4ch同時負荷ステップ](spice/step.csv)は比較器19.75→32.2 mA、負電源56→133.7 mA、正側アンプ56 mA一定。上記50%条件で1 µsのVCMP低下4.03→2.37 mV、負電源の絶対値低下24.9→14.8 mV。2 msではそれぞれ106 mV、692 mVで旧版同等。長時間Highでの電圧降下は残る。
- [抜き差し97条件](spice/vbus.csv)でUSB入力ピークは冷間0.341 A、スイッチONのまま復電1.370 A（前版1.474 A）。[追加24条件](spice/guard.csv)は5.25 V、実効容量25～120%、5 ms断など。冷間最大0.348 A、復電最大1.451 A。VREFがVCMPを超える結果はなかった。実際の保護停止や部品破壊耐性を保証する試験ではない。

### 範囲と実機確認

ngspiceでバルク容量を一律25、50、100、120%に振り、ESR 35 mΩ、ESL 0.6 nH、測定パッド各0.4 pFを仮定。ACと負荷ステップでは負電源を極性反転した等価2.5 Ω、ステップではダイオード固定降下分を引いた4.78 V、ケーブル0.2 Ω＋0.5 µHとした。portとcableは電圧100 mVpp、pumpとrawは電流100 mAppの独立注入。抜き差しには従来の非線形近似を使用。MLCCの個別DCバイアス特性、スイッチング波形、放射結合、ICのPSRRやジッタを含む実ノイズ値は未検証。

試作時はTP2・4・5・6・7を近接GNDと短い接続で測定。DCと4ch同時パルスで100 Hz、100 kHz、2 MHzと高調波、長時間Highでの負電源余裕、復電時の電流を確認する。旧版の[16ポート解析](../MGR/em3d-tp/)のIN2–IN3結合の課題は継続。今回の変更後のフル電磁界解析・信号波形の再評価は未実施。

## 再現

KiCad 10 Pythonで export.py、通常Pythonで schematics/draw.py。[DRC](pcb/drc.rpt)・[ERC](schematics/erc.rpt)は違反0件。98シンボル・228ピン・41ネット。自動実装81点、手付けLEMO 8個。配置表は旧版と同一。発注前に部品の実効容量、在庫、実装方向を確認する。

[共通ngspice環境](../spice/receiver/)で spice/noise.py、spice/vbus.py、spice/guard.py を実行。既存のMGP・MGQ・MGRの解析コードと表を参照する。
