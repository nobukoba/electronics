# Rev K　皿小ねじと六角ナットで固定するケース

基板・[JLCPCBAデータ](../jlcpcba/)はRev Kと共通。ケースの上下はねじ径と端子に合わせて選ぶ。インサートの注文・圧入は不要。ケースの上下のみPA12で別々に造形し、金具は別途用意する。旧型のふた・下ケースと混用しない。

|仕様|本体 mm|端子込み mm|造形用 STL|組立確認|
|---|---|---|---|---|
|M2 SMA|34 × 29 × 13.65|42 × 29 × 13.65|[下](m2/cad/fit/base-sma.stl)・[上](m2/cad/fit/lid-sma.stl)|[FreeCAD](m2/cad/fit/PP417-fit-sma.FCStd)・[STEP](m2/cad/fit/fit-sma.step)|
|M2 LEMO|34 × 29 × 14|42.44 × 29 × 14|[下](m2/cad/fit/base-lemo.stl)・[上](m2/cad/fit/lid-lemo.stl)|[FreeCAD](m2/cad/fit/PP417-fit-lemo.FCStd)・[STEP](m2/cad/fit/fit-lemo.step)|
|M3 SMA|41 × 29 × 13.65|49 × 29 × 13.65|[下](m3/cad/fit/base-sma.stl)・[上](m3/cad/fit/lid-sma.stl)|[FreeCAD](m3/cad/fit/PP417-fit-sma.FCStd)・[STEP](m3/cad/fit/fit-sma.step)|
|M3 LEMO|41 × 29 × 14|49.44 × 29 × 14|[下](m3/cad/fit/base-lemo.stl)・[上](m3/cad/fit/lid-lemo.stl)|[FreeCAD](m3/cad/fit/PP417-fit-lemo.FCStd)・[STEP](m3/cad/fit/fit-lemo.step)|

## M2　4本止め（標準）

[購入用の金具表](m2/cad/hardware.csv)。皿ねじは頭を含む全長12 mm、頭径4 mm、頭部厚さ1.2 mmのステンレス全ねじ。20本入り1袋で5台分。ふたの入口径は4.6 mm、皿角は設計値90°。

[TRUSCO Y826-0212](https://axel.as-1.co.jp/asone/d/69-9298-48/)（M2×12、ピッチ0.4）と[ウィルコ UNT-02](https://wilco.jp/products/U/UNT.html)（対辺4、厚さ1.6 mm）を各4個。基板の取付穴を使用。底面に対辺4.30、深さ2.50 mmの六角穴を設けた。ナット座の樹脂厚は1.0 mm。公称ねじ先端は底面より0.60 mm内側。ねじ頭の沈みはSMAで1.05、LEMOで1.40 mm。

![M2外観](m2/docs/closed-sma.png)
![M2底面、ねじを非表示](m2/docs/nuts-sma.png)

## M3　後部2本止め

[TRUSCO Y826-0312](https://www.orange-book.com/ja/c/products/index.html?itemCd=Y8260312++++++++++++++++++++++6600)（M3×12、ピッチ0.5）と[TRUSCO B25-0003](https://www.orange-book.com/ja/c/products/index.html?itemCd=B250003+++++++++++++++++++++++6600)（対辺5.5、厚さ2.4 mm）を各2個。従来のM3×8は短いため使用不可。基板の後方にねじを通し、基板は4本の位置決めピンで保持する。底面に対辺5.80、深さ3.20 mmの六角穴を設けた。公称ねじ先端は底面より0.45 mm内側。ねじ頭の沈みはSMAで1.20、LEMOで1.55 mm。

![M3外観](m3/docs/closed-sma.png)
![M3底面、ねじを非表示](m3/docs/nuts-sma.png)

## 組み立て

1. 底面からナットを入れ、平らな座面が穴の奥を向くようにする。必要に応じて弱粘着テープで一時保持する。六角穴は回り止めで、脱落防止の爪はない。
2. 基板を上から入れ、スイッチ・出力端子を合わせてCR2032の＋を上にする。M2版はふたを真上から載せる。M3版はふたを後方へ1.6 mmずらして下ろし、端子方向へ滑らせて前の爪を掛ける。
3. 上面から皿ねじを入れ、均等に軽く締める。電池交換時は外す前にナットをテープで押さえる。M3版はねじを抜いてから後方へずらして開く。
4. CADで両端子の公称干渉、ナットの挿入方向と30°回転時の引っ掛かりを確認。実際の回り止めは六角穴の造形精度とナットの公差に依存する。実物で挿入性・空回り・ねじ先端の突出・開閉耐久性を確認する。ねじ山と面取りは簡略化。造形前の試作案。

再生成には各フォルダの cad/build.py と cad/fit.FCMacro を使用。OCP、KiCad 10のLEMOモデル、FreeCADが必要。
