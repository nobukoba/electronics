# Rev MGR-TP ｜ 端子の静電気対策と速度の比較

**[MGR-LN 電源フィルター強化版](../MGR-LN/)** ｜ 試作候補。専用回路図・基板・BOM・CPL、電源リップルと負荷応答、抜き差し121条件。

[測定点マップと座標](bench/) ｜ 表面に電源・基準電圧6点とGND 3点を追加。信号測定には抵抗の既存パッド20点を使用。実装部品は従来どおり。

**[MGR-TP＋MG57の3次元電磁界と受信波形](em3d-tp/)** ｜ プローブなしで先頭は最長0.952 ns。3.439 GHzで隣接結合が目標を4.03 dB超過し、設計確定は保留。

**試作候補。** 3.3 V LVCMOSの直流入力・高速トリガー用。旧[MGQ](../MGQ/)から外形、LEMOとUSB-Cの位置、電源分離・逆流対策を維持した。信号の立ち上がりを比較した。基板のIEC 61000-4-2実放電試験は未実施。

[回路図PDF](schematics/circuit.pdf) ・ [KiCad回路図・電源一覧](schematics/) ・ [KiCad 10基板](pcb/ttl2nim-mgr.kicad_pcb) ・ [DRC](pcb/drc.rpt) ・ [接続表](schematics/connections.csv) ・ [全部品](assembly/parts.csv) ・ [BOM](assembly/BOM-MGR-DRAFT.csv) ・ [CPL](assembly/CPL-MGR-DRAFT.csv) ・ [手付け](assembly/manual.csv)

## 保護回路と確認項目

|対象|採用部品と対策|判断と副作用|
|---|---|---|
|J1〜J4 入力|D2〜D5 [TPD1E05U06DPYR](https://www.ti.com/lit/ds/symlink/tpd1e05u06.pdf)、代表0.42 pF|コネクタ側をGNDへクランプ。430 Ωを維持。入力抵抗を移動し、未実装C15/C25/C35/C45のパッドを撤去して後段の寄生容量を減らした。|
|J5〜J8 負極性NIM出力|D6〜D9 [TPD1E01B04DPYR](https://www.ti.com/lit/ds/symlink/tpd1e01b04.pdf)、DPY代表0.20 pF、最大0.23 pF|47 Ω出力抵抗のコネクタ側に双方向品を置き、通常の負パルスを通す。容量による遅れを確認。|
|J9 VBUS|D10 [TPD1E10B06DPYR](https://www.ti.com/lit/ds/symlink/tpd1e10b06.pdf)、代表12 pF|逆流防止D1の手前に追加。VBUSは5 V専用。抜き差し時の入力容量増加を再計算。|
|J9 CC1・CC2|D11・D12はD2と同じ単方向品|各CC線に1個。既存の5.1 kΩプルダウンを維持。CCの向きによる動作差は両面挿入で実測する。|
|実装・筐体|11個ともDPY、表面実装。各保護素子の2番パッド中心から最寄りGNDビア中心まで約0.57〜0.85 mm|測定点を含む228点のピン接続を照合。DRC違反・未配線0。MG57の上下STEPと追加・移動部品の[簡略干渉検査](assembly/MG57-clearance.csv)では追加TVSの最小隙間2.50 mm、対象全体ではU2の0.361 mm。造形・実装公差は未算入。|

[基板照合](export.py)では自動実装81点、手付けはLEMO 8点。D1は1番がVBLOCK、D2〜D12は1番が保護線、2番がGND。単方向品の極性・回転、[入力用](https://jlcpcb.com/partdetail/TexasInstruments-TPD1E05U06DPYR/C436349)・[出力用](https://jlcpcb.com/partdetail/TexasInstruments-TPD1E01B04DPYR/C779389)・[電源用](https://jlcpcb.com/partdetail/TexasInstruments-TPD1E10B06DPYR/C48260)の在庫と実装可否は発注時に確認する。

## 信号応答

![代表条件の旧版と保護追加版。左は負方向、右は復帰方向](spice/waveform.svg)

緑の実線がMGQ、橙の破線がMGR。電源5 V、入出力各1 m、受端50 Ω＋2 pF、入力の平坦部20 ns。左右それぞれ旧版の−0.4 V交差を時刻0とした。同じ時間軸で重ねている。

[全波形指標](spice/edges.csv) ・ [同一条件での差分](spice/comparison.csv)。DC推定振幅を基準に、負パルスの先頭は10→90%、末尾は90→10%で測定。

|モデル|先頭の時間 ns|末尾の時間 ns|先頭・末尾の時間増加の最大値|
|---|---:|---:|---|
|MGQ|0.862〜0.936|0.816〜0.877|基準|
|MGR|0.862〜0.936|0.815〜0.878|先頭は増加なし、末尾は1.33 ps|
|MGR 容量・インダクタンス増加|0.862〜0.936|0.813〜0.880|先頭0.21 ps、末尾3.42 ps|

- 電源4.75、5、5.25 Vの負荷条件、入出力各0.25、1、2 m、受端2、5 pF、入力平坦部1、2、20 ns。3.3 Vの入力ランプ各1.25 ns、送端合計50 Ω、NIM受端50 Ω。4ch High相当の電源収支で1chを計算。各54条件×3モデルと刻み確認9件で171件完走。
- 全件で先頭・末尾とも1 ns未満。−0.2、−0.4、−0.6 Vは各2回交差。公称MGRの−0.4 V到達はMGQより約7〜12 ps早く、同しきい値のパルス幅差は−26〜＋12 ps。この小さな差はモデル上の推定で、実機精度を示さない。
- 通常5 ps刻み。5.25 V・0.25 m・平坦部2 ns・受端2 pFの容量増加条件が初回に停滞したため中断し、2.5 psで再計算した。CSVではcomplete retryとした。別の刻み確認9件でエッジ時間差は最大0.030 ps未満。
- [配線形状](spice/geometry.csv)から[寄生容量とインダクタンス](spice/parasitics.csv)を再抽出。TVSの小信号モデルは入出力それぞれ0.42/0.20 pF、各0.9 nHと0.55 Ωを直列に仮定。増加条件は0.85/0.46 pF、1.8 nH。容量の電圧依存、実装ばらつき全体、全筐体3次元電磁界、4ch同時の直接結合は含まない。
- [電源解析97件](spice/vbus.csv)はMGQの挿入、開放、再投入、リセット、接点断続の各条件に12 pFを追加した。U2入力最大5.248 V、スイッチ電流最大1.262 A、ポート電流最大1.474 A。通常の抜き差しに関する解析である。

## 放電時の限界と試験

TVSの部品定格は完成品の耐圧を示さない。例えばTIのデータでは5 A TLP時、入力用は正方向14 V、出力用は9.2 Vのクランプ値が示される。さらに配線のインダクタンスでも残留電圧が増える。今回の小信号解析からIC端子の放電時電圧や破損の有無は判定できない。

試作機ではUSBシールド・LEMO外筒のGND導通とTVS実装を確認する。通電・無給電、両極性、実ケーブル接続状態で、適用する試験規格に沿って放電試験を行う。各端子の漏れ、消費電流、電源復帰、DC変換、波高、エッジと再交差を試験前後で比較する。抜き差し中の誤トリガーのみ許容し、恒久損傷・ラッチアップ・電源安定後の誤動作は許容しない。

## 再現

- KiCad 10のPythonで[export.py](export.py)と[geometry.py](spice/geometry.py)を実行する。[ケース確認](assembly/case_fit.py)はrev-mでFreeCAD Pythonにより実行し、引数に[MG57](../case/MG57/)のbase.stepとlid.stepがあるフォルダを渡す。
- [共通ngspice環境とTIモデル](../spice/receiver/README.md)を用意し、MGR/spiceで[board_values.py](spice/board_values.py)、[edges.py](spice/edges.py)、[vbus.py](spice/vbus.py)、[verify.py](spice/verify.py)、[wave.py](spice/wave.py)を実行する。基準形状と電源モデルは同じリポジトリの既存解析を参照する。
