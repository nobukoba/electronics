# Rev H ｜ 10台製作時の費用比較

[比較表CSV](budget.csv) ｜ [計算スクリプト](budget.py) ｜ [Rev G費用表](../rev-g/assembly/COST.md)

## 1台あたりの差額

|変更|Rev G|Rev H|低減額|
|---|---:|---:|---:|
|同じTPS259470LRPWRの調達先変更|2,311円|235円|2,076円|
|AD9833とAD835を下表の4個に変更|4,790円|582円|4,208円|
|追加受動部品、実装増の仮予算|計上なし|400円|−400円|
|合計|||**5,884円**|

|比較する範囲|Rev G|発振・振幅制御だけ変更|左に加えてeFuseも別調達|
|---|---:|---:|---:|
|基板側の見積済み部分|14,903円|11,095円|9,019円|
|10回転可変抵抗、コアとボビンも含める|17,918円|14,111円|12,034円|

元データは10台で固定費配賦、米ドル換算155円の前版。基板側には別調達のOPA564 × 2を含む。2段案と4段案は同じIC数・同じ仮予算で比較。調達先を変えるだけなら基板側は約12,826円。一次駆動部と発振・乗算ICを仮に全て無料にしてeFuseも安く調達しても、他費目だけで5,255円。5,000円はこの前提では達成できない。

## 新規候補と仕入れ条件

DigiKey掲載の10個単価を使用。TLV9064は20個使う。実装用の余分な部品と支給手数料は別。JLCPCBの在庫・自動実装の確約は未取得。

|候補|個数/台|参考単価|用途|
|---|---:|---:|---|
|[STM32C011F6P6](https://www.digikey.jp/ja/products/detail/stmicroelectronics/STM32C011F6P6/17071366)|1|186.70円|固定クロック|
|[TI SN74LVC1G3157DCKR](https://www.digikey.jp/en/products/detail/texas-instruments/SN74LVC1G3157DCKR/562895)|1|24.00円|振幅の切替|
|[TLV9064IPWR](https://www.digikey.jp/en/products/detail/texas-instruments/TLV9064IPWR/8038004)|2|185.80円|RC段のバッファ、基準と振幅の加減算候補|
|[TPS259470LRPWR](https://www.digikey.jp/ja/products/detail/texas-instruments/TPS259470LRPWR/14124014)|1|234.70円|同一eFuse|

[JLCPCBの支給条件](https://jlcpcb.com/help/article/pcba-parts-sourcing-instruction)と[JLCPCBの料金表](https://jlcpcb.com/help/article/pcb-assembly-price)で照会する項目は受入数量、余分な部品数、治具、フィーダ、輸送費。eFuseの追加負担が10台合計20,764円を超えれば、この部品の別調達による節約はなくなる。AD835の治具代は削減に含めていない。

**未計上**　LEMO 2個と取付け、ケース、完成トランスの巻線と試験、高圧部品、全受動部品・補助回路の確定差額、書込み、支給費、送料、税、実機試験。可変抵抗やLEMOを本人が取り付けても新規購入時の部品代は必要。
