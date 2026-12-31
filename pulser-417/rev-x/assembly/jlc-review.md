# Rev X 共通SMA・Standard　5台の製造確認

2026-12-31の参考情報。JLCの実装審査、正式見積もり、在庫確保、発注は未実施。

## 実装とケース

- [製造パッケージ](../packages/PP417-X-shared-SMA-Standard-DRAFT.zip)を1回展開し、内側のGerber ZIP・BOM CSV・CPL CSVを使用する。[展開済みの同一ファイル](../jlcpcba/shared-SMA/)も使用可能。2層FR-4、1.6 mm、ENIG、Standard PCBA、両面、完成品5枚。組立方式のStandardと1コイルのStandardは別の指定。
- [部品一覧](availability.csv)とBOMを再照合した。[5枚分の必要数](shared-SMA-5.csv)も参照。1枚あたり23品種31点、J1以外の30点がSMT。掲載の予備数を加算して5枚分を満たす。電池ホルダー3034TRの表示が最少で1,279個。LEMOは別の構成で在庫0。発注前に再確認する。
- [Standard PCBAの最小寸法](https://jlcpcb.com/capabilities/pcb-assembly-capabilities)は70 × 70 mm。単板31.15 × 25.5 mmのまま、製造側の面付け、捨て板、個片分割と完成数を確認する。J1とSW1の突き出し部にタブを置かない。工場が5枚に対応できない場合は面付け数に応じて再見積もりする。
- [SMA C496550](https://jlcpcb.com/partdetail/BatWireless-BWSMA_KEP001/C496550)の製品ページはWave Soldering表記、部品データはmanualWeld。[JLCの個別対応 §7](https://jlcpcb.com/help/article/jlcpcb-supported-personalized-services)では基板を挟むRFコネクタは手はんだ対応で1点$0.05。信号1点とシールド4点の単純換算で5枚$1.25。適用料金、作業順、治具、1.7 mmの挟み幅、共通穴へのはんだ流入を要確認。J1未実装や代替品への変更は避ける。Q1・U3の裏面回転を[実装メモ](../jlcpcba/assembly-notes.txt)で照合する。
- [ケースZIP](../compact/sma-case.zip)のbase-sma.stlとlid-sma.stlをmm単位で各5個、[JLC3DP](https://jlc3dp.com/3d-printing-quote)のSLA樹脂で見積もる。fit-sma.stepは組立参照用。側壁、皿穴、六角穴の局所肉厚と蓋の反りを確認する。CR2032とM2×10 mm皿ねじ・ナット各4個の組付け、通電と波形試験は手元で行う。

## スピード優先の配送候補

[JLC公式送料計算](https://jlcpcb.com/shipping)で日本宛ての仮重量を比較した。米ドル、輸送のみ。実梱包重量、容積、配送地域、税・手数料や通関で変わる。

|方法|0.5 kg|1 kg|輸送営業日|
|---|---:|---:|---:|
|DHL Express|16.41|18.15|1～3|
|UPS Worldwide Express Saver|9.39|9.48|3～5|
|FedEx Express|18.90|22.51|2～4|
|OCS Express|6.78|8.21|4～6|

第一候補はDHL Express。UPSとの差は$7.02～8.67。梱包後の送料、配送先での取扱い、PCBAと3DPの同梱可否、別送時の合計額を照合する。[まとめ払い](https://jlc3dp.com/help/article/how-to-combine-orders-for-jlc3dp-and-jlcpcb-products)だけでは同梱確約にならない。

[基板の簡易計算](https://cart.jlcpcb.com/quote)で外形とENIGを入力した単板5枚は通常3日、$18.80。面付け・実装・部品・ケース・送料を含まない。[JLCの納期解説](https://jlcpcb.com/help/article/smt-service-lead-time-overview)ではPCBA一括時に基板製造24時間無料枠がある。適用は個別見積もりで確認する。Standard PCBAの公称は4日以上。SMT特急は1日短縮につき$47.83が目安で配送とは別料金。[SLA樹脂の一般納期](https://jlc3dp.com/help/article/what-is-the-build-time-of-the-3d-printing-parts)は48～72時間。[2027年1月1日](https://jlcpcb.com/news/christmas-2026-new-year-2027-holiday-notice)はPCB・SMT稼働、3D造形休業。審査待ち、部材調達、手はんだ、集荷、通関を考慮し、到着日は見積画面で再確認する。
