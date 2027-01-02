# M62U ｜ 4チャンネルの電源分岐とGND帰路

**検証版・製造保留。** 低容量受端で他CHの切替による波形の乱れが減少。5.25 V複合条件の比較器電源ピーク、受端10 pF以上の速度、実機ジッターは要確認。

[回路図PDFのZIP](schematics/M62U-pdf.zip) ｜ [KiCad](pcb/M62U-KiCad.zip) ｜ [表面](pcb/top.png) ｜ [裏面](pcb/bottom.png) ｜ [測定点](bench/probes.csv) ｜ [全パッド](bench/pads.csv)

## 電源と帰路

- 各CHの比較器電源VC、アンプ正電源VP、負電源VNをそれぞれ1 Ωで分岐。CH1はR81～83、CH2はR84～86、CH3はR87～89、CH4はR90～92。各枝の100 nFとの単純RC換算は1.59 MHz。実際の応答は給電経路とコンデンサの寄生に依存する。測定は各CHのC11・13・14相当の1番と直近の2番間。
- VCとVNは内層に計8区画、VPは表層で個別配線。表面GNDはCH別の4区画で、パッドから配線とビアで帰路を確保。GNDビア260→285本。高速信号108区間は[M62T](../M62T/)と同一。
- 高速信号直下の帰路を連続させるためIn1を共通GNDとした。裏面、LEMO外導体、上流電源とVREFも共通。CH間に直流絶縁はない。USBとDCは片方だけ接続する。

## 回路解析

[全252行](analysis/results.csv) ｜ [エッジ](analysis/edges.csv) ｜ [雑音](analysis/noise_stats.csv) ｜ [電源と入力](analysis/detail.csv) ｜ [再計算用](analysis/simulation.zip) ｜ [比較元](../M62T/analysis/timing/)

![CH1受端での同期と他3本先行の比較](analysis/edges.png)

3.3 V入力、入力10–90%が1 ns、入出力各1 mの無損失同軸、50 Ω終端、受端2 pF、5 V給電を基本とした。40条件、再計算7条件、入力雑音16試行の計63条件。80 nsの観測内で−400 mVの交差は駆動CH各2回、静止CHはゼロ。

|指標|M62T|M62U|
|---|---:|---:|
|他3本同期時の静止CH1変動の最大絶対値|73.93 mV|12.14 mV|
|CH1の−400 mV交差時刻の幅、負方向|659.4 ps|7.17 ps|
|同、復帰|40.4 ps|22.27 ps|
|他3本が0.5 ns先行したCH1の負方向エッジ|2.171 ns|0.830 ns|

CH1を固定して単独・同期・他3本を±0.25、±0.5、±1、±2 nsずらした場合の最大最小差。入力に独立の10 mV RMS相当の雑音を加えた16試行では標本標準偏差最大4.62 ps、最大最小差16.69 ps。素子の固有雑音と長時間の変動を網羅せず、100 psの保証はできない。

- 同期4本の負方向・復帰の最長値は2 pFで0.829・0.831 ns、10 pFで1.006・1.025 ns、20 pFで1.386・1.400 ns。1 nsを超えたのは10・20 pF条件。2 pF同期時のCH1平坦部は−0.776 V。
- highは5.25 V、0.05 Ω、各0.25 m、比較器出力に1 pF、寄生係数1.2と保護負荷増加の複合条件。比較器電源対局所GNDの過渡最大がCH4で5.582 V、CH1で5.502 V。比較元で採用した5.5 V基準を超える。実機で局所電源とVREFを同時観測し、過渡の再現性を確認する。
- TIマクロモデル、近似した電源と配線の集中定数による予測。局所GNDの基準値は従来の0.16 nHに据え置き。GND銅箔の変更効果や直接電磁結合は未抽出。最終の表面ベタ接続調整前後で計算入力の部品、ビア、配線は一致。今回の範囲に全体3D電磁界再解析・実測は含まない。

## ケースと四隅のシルク

[ケースSTEP・STL](case/M62U-case.zip) ｜ [組立STEP](case/M62U-assembly.zip) ｜ [ケース外観](case/M62U-case.png) ｜ [表面](pcb/top.png) ｜ [裏面](pcb/bottom.png)

外寸58.18 × 64.45 × 16 mm。電源側の下半分だけにあった突起を上下共通の輪郭に統合し、反対側の約0.39 mmの段差を埋めた。四隅はR3.2 mm。電源端子のくぼみの両端をR0.74 mmでつないだ。旧上下との混用は避ける。

- [形状](case/shape.log)と[再読込検査](case/check.log)で各半体1ソリッド、STL閉形状、上下と端子・金具の体積干渉ゼロ。基板周囲に片側0.20 mmを加えた挿入経路も干渉なし。組立STEPは端子と金具中心の簡略モデル。
- USB樹脂部14.4 × 7.52 mmとDC外径14 mmを個別に確認。各方向に0.25 mm拡大した条件でケースとの最小距離はUSB 0.239 mm、DC 0.05 mm。DC側は実プラグと造形公差の確認が必要。
- 単体基板の積層時はM2対辺4 mm以下を想定。ケース収納時はスペーサーを外し、上下と基板を皿ネジとナットで共締めする。四隅の穴中心は板端から左右3.45 mm、上下3.70 mm。積層時の工具と偏心を含む半径3.35 mmの円筒は端子まで最小0.50 mm。工具の実測は未実施。
- [両面の六角形](dfm/silk-check.txt)は幅0.15 mm。座面禁止範囲の半径3.00 mmに対し、線内縁は3.02 mm以上。板端まで0.265 mm以上。H1のUSB側だけビアから離すため両面とも0.88 mmを空けた。4層銅箔・マスク・ドリル・ペースト・外形は前回と同一。

## 基板と実装

KiCad 10の[DRC・回路図照合](pcb/parity.rpt)と[ERC](schematics/erc.rpt)で違反・未配線ゼロ。対象外の項目はレポート参照。[四隅の離隔](pcb/clearance.txt)と[M62Uのケース](case/)を使用した[干渉計算](case/mechanical.log)を確認。変更・追加受動部品は2.2×1.22×1.25 mmの箱で近似し、ケース・金具・端子まで最小1.85 mm。造形公差や組立荷重は未検証。

裏面シルクは上段「By NK & Codex」、下段「Jan. 3, 2027」。[現行Gerber](dfm/M62U-gerber.zip)は表裏両方のシルクを含む12ファイル。日付と六角形の変更後はKiCadとGerberで再検査。JLCDFMは更新前の結果。

[日付変更前のJLCDFM検査](https://jlcdfm.com/viewer?pcbUploadFileId=662278452746604546)には[変更前のGerber](https://github.com/nobukoba/electronics/blob/bcf7829114ac8be267d21edda466d7be7d33c287/ttl2nim-4ch-type-c/rev-m/M62U/dfm/M62U-gerber.zip)、[BOM](assembly/M62U-BOM.csv)、[CPL](assembly/M62U-CPL.csv)を使用。表面GNDのパッド直結を外し開口警告4件を解消。PCBはDanger 0、Warning 22。内訳は[LEMOと測定点の近接](dfm/tht.csv)16件と長穴幅6件。SMTはDanger 0、Warning 0、外形突出0。追加抵抗はC22936。品番照合は在庫・実装可否の確約を含まない。NPTHファイルはNonPlated指定だが画面上はPlatedのため製造前に穴区分、長穴幅、手付け穴と測定点の保護を確認する。

## 再現

sourceを作業用M62Uにコピーし、隣のM62Tに旧基板ZIP・BOM・CPLを配置。KiCad 10 Pythonでbuild.py、inspect_pcb.py、copper.pyを実行。PowerShellの変数cli、pyにKiCad CLIとPythonを指定しexport.ps1を実行。tht.pyにはShapely 2を使う。隣のM62Tに旧組立のfit.stepを置き、FreeCAD Pythonでsmooth.py、check.pyの順に実行。両版のtiming/layout.jsonを用意しmech.pyを実行。confirm.pyの比較用previous-gerber.zipはc1d9da5のM62U-gerber.zipを使う。

回路解析の環境とTIモデルは[前版の手順](../M62T/analysis/timing/)を参照。REVはrev-m、KIBINはKiCadのbin、TI_MODELSはTIアーカイブのディレクトリ。simulation.zipを展開しtiming内に空のfinalを作り、timingからrunfinal.py、post.py、detail.pyの順で実行する。既存JSONを再利用するため再計算時は新しい作業先を使う。
