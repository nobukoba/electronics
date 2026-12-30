# Rev T 共通基板のRC・RLC実装比較

**[共通SMA](jlcpcba/shared-SMA/) または [共通LEMO 00](jlcpcba/shared-LEMO/) を選ぶ。** この2つは同じ基板でJ1を片方だけ実装。[SMA専用基板](jlcpcba/SMA-only/)は別の端子形状。各フォルダ内でGerberとCPLは共通、RC-BOMかRLC-BOMのどちらか1つを指定。組立ロットを分ける。実装28点、20品種、電源とケースは同一。JLCの在庫、ランド適合と実装審査は未確認。

|位置|[RC回路図](RC.pdf)|[Rev TのRLC回路図](../docs/circuit.pdf)|
|---|---|---|
|L1|[5.1 Ω C25197](https://jlcpcb.com/partdetail/C25197)|82 nH C40536204|
|R5|[10 Ω C22859](https://jlcpcb.com/partdetail/C22859)|5.1 Ω C25197|
|R9|10 Ω C22859|22 Ω C23345|
|C9|[1 pF C37117](https://jlcpcb.com/partdetail/C37117)|3.9 pF C1662|
|C12|[10 pF C1634](https://jlcpcb.com/partdetail/C1634)|3.9 pF C1662|

**RC版のL1には必ず5.1 Ωを実装。** 基板上のL1という参照番号をそのまま使う。部品表ではR0603、元の基板データではL0603。同一ランドで抵抗を使用する指定のため、JLCの照合時に確認する。手作業で変更する場合も5点をセットで交換する。R6は3.9 kΩ、C10は27 pFで共通。RC版は離散インダクタなし。配線や部品の寄生インダクタンスは計算に含めた。

## ngspice比較

![直結波形](direct.png)

[数値](results.csv)と[直結波形データ](direct.csv)。25 ℃、電池3 V、2.5 V近似電源、TIロジックモデル、同じ基板寄生、U3直列1 nH、刻み指定2 ps。負方向50%交差を合わせ、−3〜15 nsでPM4に対する電圧RMSEを算出。参考波形だけを−800 mVに正規化。シミュレーション出力は基線との差。単発解析で、実測・発振動作の保証なし。

|指標|PM4|RC|Rev T RLC|
|---|---:|---:|---:|
|50 Ω直結 mV|−800|−800.51|−800.12|
|半値幅 ns|3.45|3.00|3.36|
|負方向10→90% ns|1.36|0.45|1.08|
|回復90→10% ns|6.22|7.32|5.37|
|RMSE mV|0|60.15|18.20|
|U3ピーク mA|—|45.58|37.12|
|[共通版＋同軸1 m](shared.png) mV|—|−806.63|−803.85|
|[SMA専用＋同軸1 m](field.png) mV|—|−807.77|−803.94|

同軸は無損失、遠端50 Ω単終端。[電界モデル](../em/)は端子金具ごとの違いを含まない。RCは先頭に約26 mVの逆振れがある。U3の仮定を0.25 nH、0.8 pFにすると両版とも約53 mAに達する。瞬時電流の許容確認は未完了。[公差試算](tolerance.csv)は同じ乱数12組と電源設定3点ずつ、10 ps。振幅はRC 768.6〜828.1 mV、RLC 780.2〜821.5 mV。抵抗±1%、1 pFと3.9 pFは±0.25 pF、10 pFと27 pFは±5%、L1のインダクタは±2%、電源±1.5%。保証範囲ではない。

## 再現と選定

[Rev T環境](../spice/)から、variants内で python screen.py、compare.py、refine.py、trim.py、pick.py、test.py、tolerance.py を順に各々Pythonで実行。plot.py の引数 direct、shared、field で作図。screen.py は35 Ω出力の線形近似で候補を絞る。ngspiceで[122条件](search.csv)、[64条件](refined.csv)、[56条件](trim.csv)を比較（重複を含む）。L1_ohmの0.03はジャンパの近似。波高、先頭と回復の振れ、PM4誤差から[最終候補](pick.csv)を比較し、直結の−800 mVへの近さを優先した。RLCとの比較では波形と電流余裕からRLCを推奨。

python assembly.py はRev Tの製造データからRC版の回路図、両BOMを生成し、ERC、全ピンの接続、部品差分とGerber・CPLのバイト一致を検査。基板設計の正本は[Rev T](../)。RC版の回路図は部品選択用で、元の基板を上書きしない。実測では同一端子・ケーブル・帯域・終端を使い、内部プローブを外して両版を比較する。
