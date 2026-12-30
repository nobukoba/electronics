# PP417 Rev U　CR2032・2.5 V安定化電源・M2皿ねじ4本

**[設計の知見](docs/lessons.md) ｜ [6構成の試作ZIP](packages/) ｜ [初回測定](docs/bench.md)**

50 Ω直結で **約−800 mV**、半値幅約3.14 ns（ngspice単発解析、未実測）。Rev Tと同じ31.15 × 25.5 mm、TPS7A0225、取付穴4個、測定点10個。ケース形状と測定点の位置を維持。端子込み29点、21品種。**試作用。U3の瞬時電流と繰り返し動作の確認前に量産しないこと。**

[回路図](docs/circuit.pdf)・[共通KiCad](docs/PP417-U-KiCad.zip)・[SMA専用KiCad](jlcpcba/SMA-only-KiCad.zip)・[部品型番](assembly/parts-U.csv)・[試験条件と解析結果](spice/)

![裏面](docs/bottom.png)

## 電源と出力整形

[TI TPS7A0225PDBVR](https://www.ti.com/lit/ds/symlink/tps7a02.pdf) を選定。SOT-23-5、2.5 V固定、静止電流は無負荷25 ℃で標準25 nA。機器の動作電流は別。JLCの[C1693617](https://jlcpcb.com/partdetail/C1693617) は照会時にExtended、canPresaleNumber 2089。数量は注文時に要確認。

SW1のON接点を入力VINへ変更。U4の1 INと3 ENをVIN、2 GNDと4 NCをVEE、5 OUTをSHIELDに接続。4番はTI端子表で接地可。入力C13と出力C8は[10 µF 0805](https://jlcpcb.com/partdetail/C15850)。実効出力容量は0.5 µF以上が必要で、実際のDCバイアスと温度で確認する。U4のENと負荷検知のENは独立。U4の実装角はEasyEDAの部品向きから算出し、裏面の1番位置は表から透視した左下原点で(18.60,1.85) mm。[実装メモ](jlcpcba/assembly-notes.txt) に従いJLCのプレビューで確認する。

## 50 Ω単終端の出力段

基板裏のDRVとSHIELDの間に[C14 6.8 pF](https://jlcpcb.com/partdetail/2031-0603CG6R8C500NT/C1679)を追加。C12も残し、整形を二段に分けた。R9を[18 Ω](https://www.lcsc.com/product-detail/C22830.html)へ変更。回路図とKiCadの標準実装はRC。TP9はDRV。ケーブルモデルでは振れが残るので、PMTに近い波形を優先する場合はRLCを推奨。

[解析結果と限界](spice/)・[Rev Tでの比較](../rev-t/variants/)・[電界計算](em/)

|位置|RC 標準|RLC 選択時|
|---|---|---|
|R8|[1 Ω C22936](https://jlcpcb.com/partdetail/0603WAF100KT5E/C22936)|[82 nH C40536204](https://jlcpcb.com/partdetail/Coilcraft-0603HP82NXGRW/C40536204)|
|R9|18 Ω C22830|22 Ω C23345|
|R6|22 kΩ C31850|3.9 kΩ C23018|
|C9|1 pF C37117|3.9 pF C1662|
|C14|6.8 pF C1679|未実装|

同一端子で基板は共通。RLC版は[専用BOM・CPL](jlcpcba/RLC/)をセットで使用し、R8に巻線インダクタを載せる。Rev TのL1相当。C14は実装・ペースト印刷とも省くよう依頼する。共有Gerberのペースト層にはC14の開口がある。RLCは28点、20品種。R8ランドは0.90 × 0.95 mm、中心間1.70 mmでメーカー推奨との差とJLCの実装適合は要確認。Rev UのCAD干渉計算は標準RC版。RLC用の部品外形はRev Tの確認を参照。

![2.5 Vでの波形比較](spice/direct.png)

## 起動試験

[Rev Uの測定手順と故障切り分け](docs/bench.md)・[パッドの位置](docs/probes.csv)・[記録用CSV](docs/bench.csv)

- 電池を抜き、SW1をONにして1とC13の1番の導通を確認。1とGの直結は想定していない。短絡がないことを確認してから電池を入れる。
- 独立した電池式テスターで1−2は電池電圧、C13の1番−2はON時のVIN、G−2は安定化中に約2.5 V。接地型オシロのグランドはGか同軸外導体のみ。TP2に接地しない。
- J1の50 Ω単終端で発振を確認。G基準でロジックはおよそ−2.5〜0 V。内部プローブを外して波高を記録する。電源投入時とOFF直後の波形、電池低下時の発振停止も確認する。

## JLC向け試作見積用

- [SMA専用](jlcpcba/SMA-only/) はJ1の穴重なりを避ける構成。LEMOには交換不可。
- [共通SMA](jlcpcba/shared-SMA/) と [共通LEMO 00](jlcpcba/shared-LEMO/) は同じ基板で一方だけ実装。SMAは穴へのはんだ流れ、LEMOは調達とP10の仕上がり穴径の確認が必要。
- 同じフォルダ内のGerber・BOM・CPLをセットで使う。旧版のGerber・ケースとの混用不可。[実装メモ](jlcpcba/assembly-notes.txt)。Standard両面、FR-4 1.6 mm、1 oz、ENIG。RC実装は29点。assemblyのDNP版は端子後付け用。


## 専用ケースと金具

|端子|本体 mm|端子込み長さ mm|M2皿ねじ|造形用STL|組立確認|
|---|---|---:|---|---|---|
|SMA|33.95 × 28.3 × 11.35|42.05|[Y826-0210](https://axel.as-1.co.jp/asone/d/69-9298-47/) 10 mm ×4|[下](compact/fit/base-sma.stl)・[上](compact/fit/lid-sma.stl)|[STEP](compact/fit/fit-sma.step)|
|LEMO|33.95 × 28.3 × 13.70|42.49|[Y826-0212](https://axel.as-1.co.jp/asone/d/69-9298-48/) 12 mm ×4|[下](compact/fit/base-lemo.stl)・[上](compact/fit/lid-lemo.stl)|[STEP](compact/fit/fit-lemo.step)|

ナットは[ウィルコ UNT-02](https://wilco.jp/products/U/UNT.html) 対辺4、厚さ1.6 mmを4個。底の六角穴に入れ、弱粘着テープで仮止めする。基板と電池を入れ、ふたを真上から載せる。4本を対角順に少しずつ締め、ねじ先端が突出しないことを確認する。爪やスライド操作は不要。電池交換時はナットの脱落に注意。

## 検証範囲

KiCad 10.0.9の共通版と専用版でERC、DRC、未配線、回路図不一致0件。3構成で直径2.30 mmの取付穴4個、0.90 mmのSW1位置決め穴2個、10か所の測定点をGerber・ドリルデータで確認。各40形状のCADで干渉、上下方向の組立経路の離散位置、STL閉鎖性を確認。[SMA](compact/sma-gaps.csv) と [LEMO](compact/lemo-gaps.csv) で後方の皿ねじと電池ホルダーの公称最短距離はそれぞれ0.60、0.95 mm。ふたの支柱とホルダーは両版0.35 mm。LEMOとホルダーは0.74 mm。実装ずれ、樹脂の反り、ねじ掛かり、支柱の耐久性は試作で確認する。

JLCの実装審査・実機試験・[U3電流許容の確認](../rev-k/jlcpcba/margin/)は未完了。Rev Uでの電流計算は[こちら](spice/results.csv)。

再生成はRev U内で python design/schematic.py、python design/board.py、kicad-cli pcb drc --refill-zones --save-board -o drc.rpt pcb/pulser-417.kicad_pcb、python design/orders.py、python design/check_pads.py、python design/rlc.py の順。ケースは python compact/build.py（OCPとKiCad 10のLEMOモデル使用）。
