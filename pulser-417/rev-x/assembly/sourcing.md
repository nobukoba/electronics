# Rev X 調達メモ

2026-12-31の[JLC表示値](availability.csv)で、共通SMAを標準とする。[構成別の12台分](supply-12.csv)は各構成を単独で作る場合の比較。発注可能表示 canPresaleNumber から実装数と掲載 lossNumber を引いた概算で、最低購入数や工場別の割当は未反映。SMAの全4構成で数量不足なし。LEMOの2構成はJ1不足。実装承認・在庫確保前。

|箇所|採用品とJLC発注可能表示|継続性の根拠と代替方針|
|---|---|---|
|L1 全版|[LQW18AN82NG00D](https://jlcpcb.com/partdetail/C98085) 25,532|[DigiKey Active](https://www.digikey.com/en/products/detail/murata-electronics/LQW18AN82NG00D/2269208)。82 nH ±2%。旧品は16個。代替候補 [C98086](https://jlcpcb.com/partdetail/C98086) 16,813個は±5%に広がる。|
|L2 Dualのみ|[LQW18AN27NJ00D](https://jlcpcb.com/partdetail/C98072) 8,485|[DigiKey Active](https://www.digikey.com/en/products/detail/murata-electronics/LQW18AN27NJ00D/584382)。27 nH ±5%。旧品は手実装85個。代替候補 [C148128](https://jlcpcb.com/partdetail/C148128) 5,962個は±2%。標準版は引き続き10 Ω抵抗。|
|U1～U4|TI製を維持|メーカーで [1G132](https://www.ti.com/product/SN74LVC1G132/part-details/SN74LVC1G132DBVR)、[1G08](https://www.ti.com/product/SN74LVC1G08/part-details/SN74LVC1G08DCKR)、[TPS7A02](https://www.ti.com/product/TPS7A02/part-details/TPS7A0225PDBVR) はすべてACTIVE。LDOは2,089個。低消費電流とピン配置を維持。|
|BT1|[3034TR](https://jlcpcb.com/partdetail/C5213768) 1,279|SMA版で最少。[流通上Active](https://www.digikey.com/en/products/detail/keystone-electronics/3034TR/4833649)。他形状はケースと電池接触を再検証。|
|Q1|[Hottech 2SC3356](https://jlcpcb.com/partdetail/C193010) 51,226|メーカーの長期供給表明は未確認。別メーカー[FOSAN](https://jlcpcb.com/partdetail/C2926197)も4,638個表示。同名でも端子、飽和特性、容量、波形を確認するまで代用しない。|
|J1|[SMA](https://jlcpcb.com/partdetail/C496550) 85,677|JLC手実装の事前確認が必要。[LEMO](https://jlcpcb.com/partdetail/C3195418) は0個なので選択肢としてのみ保存。|

生産終了時期の保証はない。抵抗、コンデンサは0603と0805を維持。メーカーの全型番について生産状況が判明したわけではない。発注時にPCN／EOL、電圧定格、誘電体、許容差を再照合する。新しいコイルは両方ともSMT。代替候補も同一シリーズなので、シリーズ全体の終息時には他社品でランドと波形を再検証する。

## 実装とモデル

[村田仕様書 JELF243A-0024Y-01](https://datasheet.lcsc.com/datasheet/pdf/d18d069bcb310402631d9011b9a41597.pdf?productCode=C98072) の2、3、7ページに基づき、L1と共用L2の各銅箔を0.65 × 0.90 mm、内間隔0.70 mm、外幅2.00 mmとした。旧基板の外幅2.60 mmとは異なる。新しいGerber、BOM、CPLをセットで使う。標準のL2抵抗も同じランドを使用し、JLCでのはんだ量確認が必要。

新しいGerberで静電容量を再抽出。L1はQ下限34（150 MHz）、自己共振下限2 GHzから直列2.273 Ω、並列0.07723 pFを推定。L2は40（250 MHz）、3.7 GHzから1.0603 Ω、0.06853 pF。式は R = 2πfL/Q、C = 1/((2πfSRF)²L)。規格境界から作った近似で、周波数依存の実測モデルではない。[代替候補の端点試験](../spice/alternates.csv)はインダクタンスのみ変えた14条件。標準は−812.4～−800.7 mV、Dualは−833.8～−806.1 mV。自動代替は無効とする。

再取得時は各部品のJLCページを部品番号.jlcとして同一フォルダに保存し、rev-xから `python design/stock.py フォルダ名` を実行する。型番と実装点の一致を照合する。代替候補は製造BOMに含めない。
