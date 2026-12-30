# Rev C ・ はんだ付け選択式の外観案

![Rev C と Rev B の同一縮尺比較](cad/exterior.png)

[回転できる3Dビューア](cad/viewer.html) はファイルをダウンロードして Edge または Chrome で開く。ドラッグで回転、ホイールで拡大縮小。表示データは埋め込みで外部通信なし。

|モデル|SMA|LEMO 00|
|---|---|---|
|Rev C 外観検討|[STEP](cad/concept-sma.step)|[STEP](cad/concept-lemo.step)|
|Rev B 概略組立|[STEP](../rev-b/cad/fit-sma.step)|[STEP](../rev-b/cad/fit-lemo.step)|

Rev C は外形 39 × 28 × 14 mm を仮定。端子やねじ頭を除いた値。共通ケースから一方の端子だけを出す。外観用のねじ頭と端子は簡略形状。端子のねじ山は表示用の環。色はビューア上の配色。基板・端子後端・電池・ねじボスは含まない。フットプリント共存、開口、固定、内部干渉は未検証。製造には使わない。

Autodesk Fusion は [STEP 読込に対応](https://www.autodesk.com/jp/support/technical/article/caas/sfdcarticles/sfdcarticles/JPN/File-formats-supported-by-Fusion-360.html)。ファイルの「開く」から対象の STEP を選択。ソリッドとして形状を確認できる。Fusion のフィーチャ履歴は含まれない。Fusion 実機では未確認。

再生成は cadquery-ocp-novtk 8.0.1.2.0、NumPy、Pillow をインストールし、このディレクトリで python cad/exterior.py を実行。Rev B の STEP も使用。生成時に Rev C の書出し前後でソリッド数と体積を照合する。

## FreeCAD 26.3

[SMA 版](cad/PP417-C-sma.FCStd) ｜ [LEMO 00 版](cad/PP417-C-lemo.FCStd)

FCStd は単独で開ける。ツリーの「01 寸法」で CaseLength、CaseWidth、PortDiameter を mm 単位で変更すると、ケース、蓋、開口やねじ位置に反映する。端子自体の形は固定。部品を選択してスペースキーで表示を切り替える。39 × 28 mm から 41 × 29 mm に変更して再計算し、元の寸法に戻して保存・再読込を確認した。外観検討用である。

[再生成マクロ](cad/pulser.FCMacro) は同じフォルダの2つの概念 STEP を参照し、FCStd を上書きする。編集したモデルは別名で保存してから実行する。
