# PP417 Rev O　四隅の穴位置を上下左右対称にしたM2皿ねじ4本止め

基板32.0 × 25.5 mm。Rev Nから長さを1.4 mm増やし、部品表・実装座標は維持。TP5とシルク位置を調整。**基板とケースはRev Oで統一する。**

|項目|四隅共通の公称寸法|
|---|---|
|非めっき取付穴|直径2.30 mm、4か所|
|基板の各辺から中心まで|3.25 mm|
|穴の縁から基板外周まで|2.10 mm|
|ケースの各辺から中心まで|4.65 mm|
|直径4.60 mmの皿穴入口からケース外周まで|2.35 mm|
|穴間ピッチ|横25.50 × 縦19.00 mm|

表側から見て左下原点でX=3.25 / 28.75、Y=3.25 / 22.25 mm。ケースはX=4.65 / 30.15、Y=4.65 / 23.65 mm。TP5と下ケース支柱の公称すき間は0.18 mm。測定はケースから取り出して行う。

![部品側、端子が右](docs/bottom.png)

[表面](docs/top.png)・[測定点の新座標](docs/probes.csv)・[共通回路図](docs/circuit.pdf)・[共通KiCad](docs/PP417-O-KiCad.zip)・[SMA専用KiCad](jlcpcba/SMA-only-KiCad.zip)

[測定手順はRev Lと共通](../rev-l/)。基板上のGが同軸の基準。電池の負極である2に接地型オシロのグランドをつながない。

## JLC向け試作見積用

- [SMA専用](jlcpcba/SMA-only/) はJ1の穴重なりを避ける構成。LEMOには交換不可。
- [共通SMA](jlcpcba/shared-SMA/) と [共通LEMO 00](jlcpcba/shared-LEMO/) は同じ基板で一方だけ実装。SMAは穴へのはんだ流れ、LEMOは調達とP10の仕上がり穴径の確認が必要。
- 同じフォルダ内のGerber・BOM・CPLをセットで使う。旧版のGerber・ケースとの混用不可。[実装メモ](jlcpcba/assembly-notes.txt)。Standard両面、FR-4 1.6 mm、1 oz、ENIG。実装は26点。assemblyのDNP版は端子後付け用。


## 専用ケースと金具

|端子|本体 mm|端子込み長さ mm|M2皿ねじ|造形用STL|組立確認|
|---|---|---:|---|---|---|
|SMA|34.8 × 28.3 × 11.35|42.9|[Y826-0210](https://axel.as-1.co.jp/asone/d/69-9298-47/) 10 mm ×4|[下](compact/fit/base-sma.stl)・[上](compact/fit/lid-sma.stl)|[STEP](compact/fit/fit-sma.step)|
|LEMO|34.8 × 28.3 × 13.70|43.34|[Y826-0212](https://axel.as-1.co.jp/asone/d/69-9298-48/) 12 mm ×4|[下](compact/fit/base-lemo.stl)・[上](compact/fit/lid-lemo.stl)|[STEP](compact/fit/fit-lemo.step)|

ナットは[ウィルコ UNT-02](https://wilco.jp/products/U/UNT.html) 対辺4、厚さ1.6 mmを4個。底の六角穴に入れ、弱粘着テープで仮止めする。基板と電池を入れ、ふたを真上から載せる。4本を対角順に少しずつ締め、ねじ先端が突出しないことを確認する。爪やスライド操作は不要。電池交換時はナットの脱落に注意。

## 検証範囲

KiCad 10.0.9の共通版と専用版でERC、DRC、未配線、回路図不一致0件。3構成で直径2.30 mmの取付穴4個、0.90 mmのSW1位置決め穴2個、10か所の測定点をGerber・ドリルデータで確認。各37形状のCADで干渉、上下方向の組立経路の離散位置、STL閉鎖性を確認。[SMA](compact/sma-gaps.csv) と [LEMO](compact/lemo-gaps.csv) で後方の皿ねじと電池ホルダーの公称最短距離はそれぞれ0.60、0.95 mm。ふたの支柱とホルダーは両版0.35 mm。LEMOとホルダーは0.74 mm。実装ずれ、樹脂の反り、ねじ掛かり、支柱の耐久性は試作で確認する。

JLCの実装審査・実機試験・[U3電流許容の確認](../rev-k/jlcpcba/margin/)は未完了。旧版のシミュレーション値は参考値。

再生成はRev O内で python design/schematic.py、python design/board.py、kicad-cli pcb drc --refill-zones --save-board -o drc.rpt pcb/pulser-417.kicad_pcb、python design/orders.py、python design/check_pads.py の順。ケースは python compact/build.py（OCPとKiCad 10のLEMOモデル使用）。
