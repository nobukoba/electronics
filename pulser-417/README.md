# 携帯型パルサー 417

[R269-K　Basic抵抗・2段RC、EM・ngspice・JLCDFM](r269-k/)　公称−798.0 mV、3.527 ns。168条件で再交差なし。ケーブル損失と温度による幅の変動があり、製造保留。

[R269-J 2段RC・論文PM4比較](r269-j/)　評価版・製造保留。標準−808.65 mV、半値幅3.503 ns。168件のうち3件で再交差。

[R269-I2 MMCX 評価試作・検証結果](r269-i2/)　発注保留。再トリガー、温度、製造、受入試験の記録。R269-Iは不採用。見積もりでL2・R14が未選択になるのでC23140の数量も確認。

[JLCDFM・KiCad 共通手順](../JLCDFM.md) ｜ [JLCDFM の指摘履歴と KiCad DRC 設定](design/jlcdfm/)　2層・MMCX 版 R269-H の設計時と製造前に参照。以下の SMA 版とは別設計。

[Y4G 最終検査と未解決点](rev-y/timing/Y4/gnd/bottom-only/final/) ・ [図面集 A4横 4枚](rev-y/timing/Y4/gnd/bottom-only/final/Y4G-A4.pdf) ・ [水平分割・SMA片側0.20 mm](rev-y/timing/Y4/gnd/bottom-only/case/slim/)　**製造保留**

[Y4G SMA標準ケースは放熱スリットなし](rev-y/timing/Y4/gnd/bottom-only/case/slim/)。スリット付きは比較用に限定する。

[裏面34点のみ実装する版](rev-y/timing/Y4/gnd/bottom-only/)　BT1とJ1は手元で取り付ける。Economic候補。両面36点版と区別し、変更時は design/y4g_bottom.py で再生成・照合する。製造保留。

[Rev Y4G 測定点12個の最新版](rev-y/timing/Y4/gnd/)　J1外皮＝GND 0 V、電池負極＝VEE −2.5 V（安定時）。TP11 VIN、TP12 BASE追加。製造保留。

[変更前のRev Y4基板・評価](rev-y/timing/Y4/board/)　12 pF・270 Ω・U5。製造保留。裾、波高のばらつき、低電圧移行、内部波形、電磁界の収束とSMA実装の制約を確認すること。旧版の製造データを混用しない。

[旧版Rev Y3評価](rev-y/timing/Y3/)　製造保留。3 m・5 pF公称で負側を改善。裾、起動、低電圧、負荷条件とSMA実装に制約あり。旧版の発注データを流用しない。

[旧版Y2追加検証](rev-y/timing/Y2/audit/)　製造保留。Y2電磁界の格子によって再通過判定が変化。旧版の結果を製造判断に使わない。

[Rev Y2 の評価と判定](rev-y/timing/Y2/)　1 m公称は−799.2 mV、裾1.56 mV。長尺の反射と雑音による再通過が残るため製造保留。基板と部品表をY1Fと混ぜない。

[Rev Y1Fの試作データとPCB製造公差試験](rev-y/timing/short5/stability/fab/) ・ [低温での反射波形](rev-y/timing/short5/stability/fab/cold.png)

**試作候補はY1F。** Y1Gの低温・線路48 Ω・終端52 Ωで見つかった再通過を抑えるため、R7だけを10 kΩから5.6 kΩに変更。公称約−799 mV、半値幅3.46 ns。正側の振れと雑音時の再通過は残る。SMA差込部の実寸・はんだ付け・実機試験の確認前。発注保留。

[Rev Y1Gの回路図・試験結果](rev-y/timing/short5/stability/)は、1 m・5 pFで部品差と線路不整合を含めて評価した比較元。Y1SからC9だけを変更。実測前。

[AI向けの開発再現手順](rev-y/REPRODUCE.md) ・ [比較波形](rev-y/timing/short5/stability/comparison.png)

旧Y1Gの従来試験ではC9を3.9 pFから2.2 pFに変更すると、格子を細かくしても−10 mVの再通過は不整合72例で0件だった。公称−799.2 mV、半値幅3.463 ns。復帰後の最小余裕は約1.55 mVで、2 mV RMSの雑音を加えた試験では4608回中2回の複数検出が残る。

[Rev Y1Sの試験結果と図面](rev-y/timing/short5/)は5 pF・50 Ωで−800.3 mV、半値幅3.44 nsの試作候補。実測前。

CR2032駆動、50 Ω終端で−800 mVを目標とした試作設計。実測前。**比較元は[Rev Y1M](rev-y/timing/match/)。** [Rev Y](rev-y/)と同じ基板でY1Kから定数4点を変更。 [3D組立図](rev-y/compact/assembly.jpg)と[計算波形](rev-y/timing/match/Y1M/comparison.png)を参照。

[Rev X](rev-x/) は前版。 高周波NPNで出力を駆動し、標準版と2コイル版を各46条件で比較。実装前の確認事項はRev Xを参照。

[Rev W](rev-w/) は比較用に保存。 コイル1個、共通基板＋SMA。2コイルへの組み替えにも対応。

[旧Rev W製造セット](rev-w/packages/PP417-W-shared-SMA-Standard-DRAFT.zip) ｜ [公差と長時間波形](rev-w/spice/) ｜ [実装選択](rev-w/packages/)

## 以前の設計

[Rev Vの解析](rev-v/spice/) ｜ [Rev V試作9構成](rev-v/packages/)

[Rev Uの設計の知見](rev-u/docs/lessons.md) ｜ [Rev U試作用データ6構成](rev-u/packages/) ｜ [初回測定・故障切り分け](rev-u/docs/bench.md)

**[Rev U ・ RCの立ち下がりを改善、同じ基板にRLCも実装可能](rev-u/)**

**[Rev T共通基板 ・ RC版とRLC版の比較、選択用BOM](rev-t/variants/)**

**[Rev T ・ PMT波形を82 nHで整形、50 Ω直結で約−800 mV](rev-t/)**

**[Rev S ・ U3電流低減と電磁界解析、50 Ω直結で約−800 mV](rev-s/)**

**[Rev R ・ 50 Ωで−800 mV目標、2.5 V LDO、31.15 × 25.5 mm](rev-r/)**

**[Rev Q ・ 2.5 V LDO搭載、31.15 × 25.5 mm、50 Ωで−100 mV目標](rev-q/)**

**[Rev P ・ 四隅の余白1.25 mm、31.15 × 25.5 mm基板](rev-p/)**

**[Rev O ・ 四隅の穴の余白を2.10 mmに統一、32 × 25.5 mm基板](rev-o/)**

**[Rev N ・ M2皿ねじ4本止め、30.6 × 25.5 mm基板](rev-n/)**

**[Rev M ・ 29 × 25.5 mm 基板とM2ねじ2本のケース](rev-m/)**

**[Rev L ・ 裏面測定パッド10点と到着時の切り分け手順](rev-l/)**

**[Rev K ・ 立ち下がりの振れを抑えたPMT模擬パルサー](rev-k/)**

**[Rev J ・ 側面電源スイッチ、CR2032、横付けSMA / LEMO 00](rev-j/)**

**[Rev I ・ CR2032、横付けSMA / LEMO 00選択基板と平らなケース](rev-i/)**

**[Rev H ・ 34 mmケースとTI公式モデルによる解析](rev-h/)**

**[Rev G ・ 実測PM4波形に合わせたPMT模擬パルサー](rev-g/)**

**[Rev F ・ Model 417の報告値に合わせた6 ns負パルス設計と波形比較](rev-f/)**

**[Rev E ・ C496551 / LEMO 00 共通基板、ケース、ナット干渉検査](rev-e/)**

**[Rev D ・ 同じ5穴にL字SMAまたはLEMO 00を実装する小型パルサー](rev-d/)**

**[Rev C SMA 実装仕様・設計と発注前確認データ](rev-c/sma/)**

**[Rev C ・ 端子はんだ付け選択式の PCB と組立モデル](rev-c/)**

# Pocket Pulser 417 ・ Rev A

Phillips Scientific Model 417 を参考にした独自設計。CR2032 1個で動作し、50 Ω 終端の機器へ負パルスを送る。両面実装、SMA 出力。交換式は [Rev B の共通基板とパネル](rev-b/) を参照。**試作前。実測と JLC の実装審査は未完了。**

[回路図 PDF](docs/circuit.pdf) ｜ [KiCad 10 一式](docs/PP417-A-KiCad.zip) ｜ [表面](docs/top.png) ｜ [裏面](docs/bottom.png) ｜ [ケース STEP](cad/sma/fit-draft.step)

KiCad で編集するには ZIP を展開して pulser-417.kicad_pro を開く。ライブラリ同梱。表裏画像は部品モデルを省いた基板表示。

|設計資料|内容|
|---|---|
|[回路図](schematics/)・[PCB](pcb/pulser-417.kicad_pcb)|31.9 × 24.8 × 1.6 mm、2層、取付穴 4 × φ2.3 mm|
|[実装](assembly/)|JLCPCB 品番、BOM、CPL、12〜24台の概算|
|[Gerber](gerber/)|単板確認版、面付け前|
|[ケース](cad/sma/)|JLC3DP PA12 用、筐体 36 × 28 × 13.7 mm|
|[設計生成と検査](design/)|KiCad 10.0.9 で ERC、DRC、未配線、回路図と PCB の不一致は各0件。19部品・51端子・10ネットを照合|

## 接続と評価

**電池のプラス側が SMA 外導体 SHIELD（測定の 0 V）。** 電池マイナス VEE は約 −3 V。接地された計測器の GND を VEE につなぐと外導体経由で電池を短絡し得る。最初は電池を外し、絶縁された電流制限付き電源で確認する。

1. 電池極性と短絡の有無を確認する。無負荷では発振停止を想定し、中心導体は 105 kΩ 経由で約 −3 V に偏る。接続時の過渡も測定する。
2. SMA 同軸の受信側で一度だけ 50 Ω 終端する。低い直流抵抗で発振する仕組みのため、50 Ω の厳密な判別や AC 結合入力での動作は保証しない。
3. 3 V で振幅、半値幅、周波数、反射、消費電流を測る。電圧低下時の動作と抜去後の停止も確認する。受信器の入力規格と照合してから接続する。

## ngspice 41 での予測

[発振モデル](spice/reva-rate.cir) と [出力モデル](spice/reva-edge.cir) は別々の動作モデル。3 V、しきい値 1.685 / 0.99 V で約 9.93 kHz。出力抵抗 15 Ω、遅延 3.5 ns、片道 5 ns の同軸と 50 Ω 負荷で −0.781 V、半値幅 7.89 ns、ピーク吸込電流 20.85 mA。出力段の推定源抵抗は約 62 Ω。配線の特性インピーダンスは未管理。

[周波数 CSV](spice/results/reva-rate.csv) のしきい値例で約 7.93〜12.10 kHz。[出力 CSV](spice/results/reva-edge.csv) では同じ出力抵抗で 2.7 V 時に −0.703 V。実 IC の電圧依存性や寄生、電池内部抵抗を含む保証値ではない。NIM 適合と原機との一致は未確認。

[旧 LEMO 案](legacy-LEMO.md)、cad/mjf、cad/cnc、spice/output.cir、simulate.py、wave.png は比較用の旧資料。Rev A には reva 系の結果を使う。

[Rev C の外観と Rev B の比較・3Dビューア](rev-c/)
