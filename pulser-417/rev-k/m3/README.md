# Rev K 用 M3ケース

[Rev K基板・実装データ](../jlcpcba/)のまま使用する。JLC3DPでインサートを取り付けられるよう、後端に14 mm角の取付面を2か所確保。M2版より全長が11 mm増える。天面は平らで、ねじは底面から締める。M2版と上下を混用しない。

|端子|本体 mm|端子込 mm|PA12造形用|組立モデル|
|---|---|---|---|---|
|横付けSMA|45 × 29 × 13.65|53 × 29 × 13.65|[下](cad/fit/base-sma.stl)・[ふた](cad/fit/lid-sma.stl)|[FreeCAD](cad/fit/PP417-fit-sma.FCStd)・[STEP](cad/fit/fit-sma.step)|
|LEMO 00|45 × 29 × 14|53.44 × 29 × 14|[下](cad/fit/base-lemo.stl)・[ふた](cad/fit/lid-lemo.stl)|[FreeCAD](cad/fit/PP417-fit-lemo.FCStd)・[STEP](cad/fit/fit-lemo.step)|

![外観](docs/closed-sma.png)
![ねじ位置](docs/switch-sma.png)
![インサート](docs/inserts-sma.png)

## 注文と組立

1. 選んだ上下のSTLを各1個造形する。[JLC3DPのインサートサービス](https://jlc3dp.com/help/article/threaded-insert-service) はふたのみ Type 4 M3×4×3 を2個。内面側から面一に取り付ける。[共通位置指定図 PNG](docs/insert-order.png) を添付する。造形用の個別ふたは下穴径3.6、深さ5 mm。組立モデルでは取付後の外径4 mmを表現しているので造形用に使わない。
2. [TRUSCO Y826-0308](https://www.orange-book.com/ja/c/products/index.html?itemCd=Y8260308++++++++++++++++++++++6600) ステンレス十字皿小ねじ M3×8、ピッチ0.5 mmを2本別途用意。頭径6、厚さ1.75、90°想定。底面から0.20 mm沈み、インサート長3 mmに対して先端到達3.10 mm、穴底まで1.90 mm。
3. 基板を下ケースの4本の位置決めピンに合わせ、スイッチと端子を溝に通して上から入れる。CR2032は＋を上にする。ふたを後端側へ1.6 mmずらして下ろし、端子側へスライドして前の爪2個を掛ける。後ろの穴を合わせて底面からねじを締める。電池交換時はねじを外し、ふたを後ろへずらしてから持ち上げる。
4. 公称CADで両版とも33ソリッド、干渉と組立経路を離散位置で検査。取付面14 × 14 mmと下穴周囲の肉厚3 mm以上を確保。爪のすきま、ねじ座、基板の押さえ、造形収縮、実際の取付可否・強度は試作と工場審査で確認する。発注前。

再生成は cad/build.py（OCP、KiCad 10のLEMOモデル）、cad/fit.FCMacro（FreeCAD）、cad/order.py（Pillow、Arial）の順。
