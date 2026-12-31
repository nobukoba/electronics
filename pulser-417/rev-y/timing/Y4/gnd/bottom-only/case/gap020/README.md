# SMA片側0.20 mm 試作版

[造形用STL](Y4G-SMA-020-STL.zip) ・ [組立とケースSTEP](Y4G-SMA-020-CAD.zip) ・ [標準0.30 mm版](../)

![開口](detail.png)

SMAの公称6.50 mm角に対して開口6.90 mm角。上蓋と底はこの版で揃える。M2×10 mm、頭の沈み0.30 mm、外形、基板は共通。親版のねじ掛かりの制約と製造保留を引き継ぐ。

47形状で公称干渉なし。上下ケースのSTLは閉じている。[SMAとケース](sma-gaps.csv)は最短0.20 mm。[ケーブルナット](nut-check.csv)の対辺8 mmの回転包絡は2.49 mm。親版と同じ局所静解析で開口上部の2 N荷重時、0.23 mmの格子設定で最大主引張応力3.24 MPa、変位0.00267 mm。[結果](strength.csv)は実測や破壊強度保証を含まない。

[JLC3DPの一般的なSLA寸法公差](https://jlc3dp.com/capabilities/3d-printing-service/stereolithography)は100 mm未満で±0.2 mm。[位置ずれ試算](alignment.csv)では正方形の包絡を用い、開口幅が0.2 mm縮むと中心ずれの限界は傾きなしで0.10 mm、軸回り1°で0.044 mm。負値は中央でも干渉する場合。SMA寸法・塗装厚の誤差は含まない。SMAの本はんだ前にケースで仮合わせし、無理に締めない。

再現は親版の準備後、新規の作業場所で python design/y4g_vent.py --gap020 を使用。python design/y4g_gap.py で位置ずれを試算。強度は親版の手順でこの版のSTEPを入力し、出力先を分ける。
