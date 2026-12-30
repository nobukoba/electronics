# Rev V の電界と伝送線路

![R9前後の電位](potential.png)

## U3周辺の3次元静電界

[共通版Gerber](../gerber/PP417-V-single-DRAFT.zip)の表裏銅箔を平面格子に描画。Gerber座標(12.5,12.5) mmを中心に、PINとDRVを順に1 V、他の導体を0 Vとして div(ε grad V)=0 を有限体積法と前処理付き共役勾配法で解く。側面0 V、上下端の法線電束0。図は基板裏面の電位で、電界強度ではない。銅35 µm、FR-4厚1.53 mm、比誘電率4.3。

[格子依存性](cap.csv)の12 mm角、xy刻み0.075 mmでPIN 0.545 pF、DRV 0.749 pF。Rev Uで0.625 pFだったDRVを更新し、ngspiceには0.75 pFを使用。

周囲導体を固定した自己容量に近い値で、相互容量や同時スイッチング、ビア筒、部品本体、電池、ケース、レジストは省略。格子による誤差が残る。

## 出力ランド断面

X=2.20、中心Y=13.10 mmの断面を有限体積法で再計算。真空容量C0と基板込みの容量Cから準TEM近似で L=1/(c² C0)、Z=√(L/C)、遅延=√(LC)。比誘電率4.3、端部細分化5 µm。

|構成|幅 mm|Z Ω|遅延 ps/mm|Dual 1 m先の50 Ω波高|
|---|---:|---:|---:|---:|
|[SMA専用](field.csv)|1.20|49.90|5.38|−803.69 mV|
|[共通基板](shared.csv)|1.30|48.61|5.40|−803.54 mV|

[専用版](../spice/save-field.cir)と[共通版](../spice/save-shared.cir)はランド長4.8 / 4.4 mmを一様線路に置換、遷移部1.5 nHと0.5 pF、接点0.5 nHと0.5 pF、無損失50 Ω同軸1 m、速度係数0.66、時間刻み2 ps。[直接終端](../spice/results.csv)は遷移部の集中定数も異なるため差を同軸だけに帰属できない。共通版のSMAとLEMO金具は区別していない。端子全体のS11、RLC版インダクタの磁界結合、放射、3次元フルウェーブ解析は対象外。

Python、NumPy、Pillow、Arialを使用。python cap.py、python plot.py、python field.py、python shared.py の順。Gerber読み込みは本版に限定。基板変更時にはspice/opt.pyの容量定数も更新する。
