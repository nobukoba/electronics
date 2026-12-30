# Rev U 試作見積用ファイル

各ZIPを展開し、**中のGerber ZIP、BOM、CPLを同じ組で**使用する。外側のZIPは配布用。READ-FIRST.txtは実装担当への連絡事項。未発注・未実測で、JLCの調達と実装審査は未完了。

|J1の選び方|RC・29点|RLC・28点|
|---|---|---|
|SMA専用。共通穴を避けたい場合|[RC一式](PP417-U-SMA-only-RC-DRAFT.zip)|[RLC一式](PP417-U-SMA-only-RLC-DRAFT.zip)|
|共通基板にSMAを実装|[RC一式](PP417-U-shared-SMA-RC-DRAFT.zip)|[RLC一式](PP417-U-shared-SMA-RLC-DRAFT.zip)|
|共通基板にLEMO 00を実装|[RC一式](PP417-U-shared-LEMO-RC-DRAFT.zip)|[RLC一式](PP417-U-shared-LEMO-RLC-DRAFT.zip)|

共通基板はJ1を片方だけはんだ付けする。実装後の交換にははんだ除去が必要。J1はSMAがBWSMA-KE-P001（C496550）、LEMOがEPL.00.250.NTN（C3195418）。標準RCではR8が1 Ω。RLCではR8に82 nHを載せ、C14の実装とステンシル開口を省く。**共通Gerberのペースト層にはC14開口があるので、RLC見積時に印刷除外を指定し承認前に確認する。**

[端子別のケース・ねじ](../#専用ケースと金具)とCR2032は別手配。共通基板であってもケースは端子に合わせる。製造条件はStandard両面、FR-4 1.6 mm、1 oz、ENIGを想定。[実装指示](../jlcpcba/assembly-notes.txt)と[測定手順](../docs/bench.md)も参照。

[SHA-256一覧](SHA256SUMS.txt) ｜ [元データ](../jlcpcba/) ｜ [再生成・検査コード](../design/bundles.py)

再生成時はRev Uの設計生成後に python design/bundles.py を実行する。実装点数、部品番号、BOMとCPLの参照番号、両方式の座標、同じ基板のGerber一致、ZIP内容を検査する。JLCの製造審査は別途必要。
