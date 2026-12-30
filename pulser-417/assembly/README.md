# Rev A ・ Standard PCBA 両面

[品番と JLC カタログ](parts-A.csv) ｜ [BOM](BOM-A.csv) ｜ [単板 CPL](CPL-A.csv) ｜ [価格記録](prices-A.csv)

12種類19点。表は BT1、裏は J1 を含む18点。電池は実装後に挿入する。全品のカタログ掲載を確認した。発注時に在庫、最低購入数、実装可否を再確認する。

## 実装プレビューと製造審査での確認

- CPL は基板を表から見た左下原点、右へ X、上へ Y、単位 mm。裏面座標も共通。回転は KiCad 基準。JLC ライブラリとの差をプレビューで補正する。
- [U1〜3 C403723](https://jlcpcb.com/partdetail/C403723) の1番は裏面から見て左上。表から透視すると右上。
- [BT1 C5213768](https://jlcpcb.com/partdetail/KEYSTONEELECTRONICS-3034TR/C5213768) は [3034TR 図面](https://datasheet.octopart.com/3034-Keystone-datasheet-62113088.pdf) 参照。正極パッド間隔 21.97 mm、Y 方向。中央 5 mm 角は負極接点でペーストなし。CR2032 はプラスを上にし、横からの挿入性を確認する。
- [J1 C496550](https://jlcpcb.com/partdetail/BatWireless-BWSMA_KEP001/C496550) は SMA メス。Standard 限定、ウェーブはんだ扱い。[図面 6 ページ](https://datasheet.lcsc.com/datasheet/pdf/7c879a63da0ce2c4dfeca5bcba605d6f.pdf#page=6) の隙間 1.7 mm に対して仕上がり板厚と公差を照合する。CPL はランド中心 (2.7, 12.4)。左向き、裏に信号5、両面にシールド1〜4。ペーストなし。基板端を挟むため JLC に手付けを含む対応可否を確認する。承認までは発注保留。
- [Standard の実装条件](https://jlcpcb.com/capabilities/pcb-assembly-capabilities) に合わせ最小 70 × 70 mm を想定。2列3行、外周各5 mm、行間2 mm、中央24 mm で 97.8 × 88.4 mm。左右から中央へ SMA が各9.5 mm 出て残り5 mm。治具、タブ、分割、搬送、端子間隔は未確認。面付け後は Gerber と CPL、BOM を同時に更新する。

## 概算・見積取得前

[試算 CSV](budget.csv) は [budget.py](budget.py) で再計算できる。1 USD = 150 円、6面取り。税・関税は別途。組立作業は基板実装まで。

|数量|中央総額|中央単価|想定単価幅|
|---|---:|---:|---:|
|12台|37,388円|3,116円|2,273〜4,178円|
|18台|44,583円|2,477円|1,790〜3,460円|
|24台|51,778円|2,157円|1,549〜3,101円|

中央条件は [JLC 公開料金](https://jlcpcb.com/help/article/pcb-assembly-price) を参考に両面セットアップ $51.12、ステンシル $16.42、装填12種 × $1.53、治具 $16.42、基板 $18、送料 $25、その他 $8。1台あたり部品参考額 $1.3404 に予備 $1、ケース上下 $4、電池・ねじ $1.50、SMT 45点と手付け5点相当 $0.154 を仮定。少量では両面実装の固定費が大きく、小型化だけで安くなるとは限らない。

## 着脱式 LEMO 00 出力

本体は J1（標準 SMA メス）を固定し、LEMO 00 を使うときだけ [LEMO ASA.00.250.NTL](https://www.lemo.com/int_en/pdf/ASA.00.250.NTL.pdf) を外からねじ込む。ケースの分解やはんだ付けは不要。出力は1系統。

|使用時|本体から受信側への接続|
|---|---|
|SMA|J1 → SMA オス付きケーブル → 50 Ω 終端|
|LEMO 00|J1 → ASA.00.250.NTL（SMA オス → NIM-CAMAC 00 メス、50 Ω） → LEMO 00 オス付きケーブル → 50 Ω 終端|

アダプターは別売の外付け品。基板実装用 BOM・CPL、予算、ケース外接寸法に含めない。JLC での調達は未確認。装着時には突出長と J1 への荷重が増える。試作時に SMA ナットとケースの隙間、着脱時の基板固定、変換前後の波形を同じ負荷で確認する。既存の解析はアダプターを含まない。
