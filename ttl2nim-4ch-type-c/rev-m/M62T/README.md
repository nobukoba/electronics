# M62T ｜ 電源フィルター強化・LEMOと実装部品の間隔拡大

[基板表](pcb/top.png) ・ [裏面](pcb/bottom.png) ・ [KiCad](pcb/M62T-KiCad.zip) ・ [回路図PDF](schematics/M62T-pdf.zip) ・ [Gerber](dfm/M62T-gerber.zip) ・ [BOM](assembly/M62T-BOM.csv) ・ [CPL](assembly/M62T-CPL.csv) ・ [ケース上下 STEP/STL](case/M62T-case.zip) ・ [組立STEP](case/M62T-assembly.zip)

**検証版、製造保留。** [受端波形・ジッター検証](analysis/timing/)では、非同期時の負方向1 nsと交差時刻変動100 psを超過。 [M62S](../M62S/)の実装部品に対する近接警告12組すべてを解消。高周波の電源ノイズ低減を優先し、直列抵抗を増やさず充電電流の増加を評価した。

![部品面](pcb/top.png)

## 実装・製造性

2027-01-02 [最終JLCDFM](https://jlcdfm.com/viewer?pcbUploadFileId=662269696849936386) 画面転記。同一4層ZIPとBOM・CPLで確認。31品種全て一致、表面103点、J9 C3151650、J10 C129006、C85/C86 C96446。LEMOは手付け。部品一致は在庫と工程承認を保証しない。[入力ハッシュ](SHA256SUMS)

|項目|Danger|Warning|画面上のGood|
|---|---:|---:|---:|
|THT対SMD|0|16|34|
|長穴幅|0|6|3|
|パッド間隔|0|0|88|
|ビア対パッド|0|0|3|
|マスク開口の配線露出|0|0|8|
|シルク対穴|0|0|5|
|実装の部品間隔|0|0|50|
|実装の衝突|0|0|2|
|部品対基板端|0|0|1|
|部品突出|0|0|0|

- PCB合計Danger 0、Warning 22。SMT合計Danger 0、Warning 0。J10端距離0.95 mm。Goodの表示数には上限がある。[KiCad DRC・回路照合](pcb/parity.rpt)と[ERC](schematics/erc.rpt)は違反なし。
- [30組の比較](dfm/comparison.csv)は前版と同じM62Qのパッド形状・相対位置を基準に、M62Tの銅箔外縁距離を算出。対象12組は2.107～2.960 → 3.354～4.140 mm。JLCDFMの境界は3.05 mm。[近傍全体](dfm/tht.csv)の残りはTP22/32/42/52の2.59 mmが8組、TP20/30/40/50の2.60 mmが8組。測定点は維持した。
- [初回](https://jlcdfm.com/viewer?pcbUploadFileId=662268386184015873)は17組。ビアとシルクでDanger計4。C7を右へ0.65 mm移動し、ビアと裏面見出しを調整。[2回目](https://jlcdfm.com/viewer?pcbUploadFileId=662269341103157249)は16組、Danger 0。残ったパッド間隔とマスク開口各1件はC86周辺のGNDビアを再配置して解消。
- NPTHも画面ではPlatedと表示。M62T-NPTH.drlはNonPlatedでφ2.50の4穴とJ10のφ2.80。製造前に穴区分、長穴幅、手付け穴へのはんだ流入と測定点の保護を確認する。

## 電源

USB-CまたはDCの一方を使用。保護・OR後のVSWから正電源側PF1と負電源生成側NF1にそれぞれ[10 µF、25 V、0603](https://jlcpcb.com/partdetail/C96446)を1個並列追加。C80＋C85、C81＋C86で各20 µF。どちらも2.4 Ω → 20 µF → 2.4 Ω → 10 µF。比較器15 Ω、アンプと負電源出力各1 Ωを維持。R71～73は値を変えずに配置を調整。1段目の追加容量は合計20 µF、5 Vまでの追加電荷は公称100 µC。

[ngspice比較16条件](analysis/filter.csv) ・ [実行コード](source/filter.py)。VSW基準、10 Hz～100 MHz、各抵抗の直列1 nH、各コンデンサ15 mΩ・0.8 nHを仮定。10 µF品の実効値を全数3または10 µFとして感度評価。100 nFは公称。公称での電圧伝達量を示す。

|観測点|10 kHz S → T (dB)|100 kHz S → T (dB)|
|---|---:|---:|
|VCMP|−45.16 → −48.58|−93.50 → −99.40|
|VAMP|−23.72 → −27.14|−70.06 → −75.96|
|VPUMP|−13.50 → −16.96|−47.40 → −53.30|

3 µF仮定では100 kHzで約5.3 dB改善。低周波の改善は小さい。モデルの掃引範囲で0 dBを超えるピークなし。VSWを0→5 Vに直線上昇させた受動部だけの最大充電電流は公称5 msで80.8→100.8 mA、2 msで200.6→250.4 mA、0.5 msで660→839 mA。**実際の入力突入電流ではない。** eFuseの立ち上がり・電流制限、ケーブル、IC負荷、チャージポンプの変換動作、負電源出力側、GND結合を含まない。実機で入力電流と端子電圧を同時測定する。5.5 Vの全条件での余裕、熱、全波電磁界、実機でのタイミングは未確認。

## ケースと測定

基板53.50 × 60.30 mm、ケース約58.18 × 64.45 × 16 mm。電源部と信号部を1.40 mm離し、LEMO間隔10 mmを維持。取付穴ピッチ46.60 × 52.90 mm。左右3.45、前後3.70 mm、M2対辺4 mm、[両面確保径6 mm](pcb/clearance.txt)。M62S用と混用しない。[CAD検査](case/mechanical.log)と[工具・プラグ検査](case/verification.log)。組立図は簡略モデル。USB肩14.4 × 7.52 mm・端子面から1.85 mm、DC肩φ14・1.30 mmの各単独条件。現物公差と造形強度は未確認。

[全パッド・最寄りGND](bench/pads.csv)と[測定点](bench/probes.csv)は部品面左上基準。手動プローブ、給電前確認、信号試験は[M62Sの実機確認](../M62S/#実機確認)に従い座標は本版を使う。電源投入時はTP1に対しTP12→TP2、TP13→TP14、TP4、TP6、TP7を短い局所GNDで比較。過電流・異常電圧で停止。実測合格の記録なし。

再生成時はsourceを作業ディレクトリにコピーし、隣のM62Sに基板ZIP、BOM、CPL、組立ZIP内のfit.stepを置く。KiCad 10 Pythonでbuild.py、inspect_pcb.py、copper.pyを実行。CLIとPythonのパスを変数cli、pyに指定しexport.ps1を実行。FreeCAD 26.3 Pythonでcase.py、check.py、c7.py、Shapely 2でtht.py、NumPyとngspiceでfilter.pyを実行。
