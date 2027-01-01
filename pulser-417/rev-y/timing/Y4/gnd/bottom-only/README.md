# Y4G ｜ 裏面のみJLC実装・BT1とJ1は手元で取り付け

[Y4G 最終検査と未解決点](final/) ・ [図面集 A4横 4枚](final/Y4G-A4.pdf) ・ [段付き分割・SMA片側0.43 mm](case/slim/)　**製造保留**

**標準ケースは段付き分割・放熱スリットなし、SMA周囲は片側0.43 mm。必要に応じて開口を手仕上げする。** SMA用、34.35 × 28.70 × 11.85 mm（コネクタ突起を除く）。M2皿ねじとナット各4個で固定する。

![スリットなしの標準仕様](case/slim/closed.png)

[造形用STL](case/slim/Y4G-SMA-slim-STL.zip) ・ [組立STEPと上下ケース](case/slim/Y4G-SMA-slim-CAD.zip) ・ [開口の手仕上げ・組立確認](case/slim/) ・ [旧ケースの電磁界解析](validation/plain/grid.csv) ・ [スリット有無の比較](validation/)

JLC3DPにはZIPを展開して lid-sma.stl と base-sma.stl を各5個、原寸mmで指定する。組立STEPは確認用。再生成はY4Gの作業用エクスポートを指定し、rev-y から python design/y4g_vent.py を実行する。標準の出力は Y3_WORK 配下の plain/compact/fit。

**見積もり用。製造保留。** [両面版](../)と回路、パッド、ケース、A4回路図は共通。5枚、31.15 × 25.50 mm、2層FR-4、1.6 mm、1 oz、緑、白文字、ENIG。片面は部品の実装面を指す。銅箔は両面とも残す。

SW1はSMAを左にした正面で左OFF・右ON。上蓋に凹文字、基板裏面に左右反転したシルクを配置。

表面シルクは SMA 側の上部に「NK by Codex」「Jan. 1, 2027」を2行で印刷し、J1は下に移動。基板を[表から確認](../top.png)。

## JLCPCBに渡す3ファイル

1. [Y4G-Bottom-Gerber.zip](Y4G-Bottom-Gerber.zip)　表面ペーストだけを除外。残り10ファイルは両面版とバイト一致。
2. [Y4G-Bottom-BOM.csv](Y4G-Bottom-BOM.csv)　部品34点、24品番。L2とR14は同じ27 Ωを異なるランド形状で使用。
3. [Y4G-Bottom-CPL.csv](Y4G-Bottom-CPL.csv)　全34点がBottom。座標と角度は元版のまま。手作業で反転しない。

[実装確認依頼案](DFM.md)は問い合わせ用。[手配リスト](hand-parts.csv)と[在庫記録](availability.csv)を実装BOMに混ぜない。親フォルダの両面用ファイルとも混用しない。

## 適用条件

[公式能力表](https://jlcpcb.com/capabilities/pcb-assembly-capabilities)に合わせてEconomic、Bottomだけを指定。確認時点の公開部品ページは24品番ともEconomic and Standard。5台分と想定ロスを上回る掲載在庫を確認。数量別の確定単価、引当や工場承認は未取得。[工具穴](https://jlcpcb.com/help/article/how-to-add-tooling-holes-for-pcb-assembly-order)が必要なため、製品内の穴追加を許可せず捨て基板への追加を相談する。SW1の張り出し、コネクタ端部の板厚、取り代、実装回転、CPL照合を注文画面で確認。Vカット不可。Economicで扱えない場合はStandard片面で再見積もり。

[公式料金表](https://jlcpcb.com/help/article/pcb-assembly-price)を使った参考計算は、初期費用8.18、ステンシル1.53、拡張部品13種類を各3.07、435接合を各0.0016、部品11.80、旧版の基板概算18.80で約80.92米ドル。ケース、別買いのBT1・J1、電池、ねじ、送料、税、工程用外枠や個別加工は別。実装サービスの画面で更新する。

## 手元での組み立て

- 電池を外した状態で、表面のBT1に3034TRを取り付ける。中央の電池負極接触面にははんだを盛らない。電池の＋面はホルダー側。
- J1はBWSMA-KE-P001。表面から見て左向き、長い中心信号ランドは電池側。外皮の脚は両面。公称1.70 mmの溝に対し基板標準公差の上限は1.76 mmなので、現物を仮合わせし、広げたり押し込んだりしない。LEMOは同時実装しない。
- 極性、はんだブリッジ、電源短絡を確認してから電池を取り付ける。接地式オシロの基準はJ1外皮のGND。電池負極VEEとの短絡に注意。[測定方法と残課題](../README.md)を参照。

## 再現・検査

rev-yで親フォルダの再生成後、Shapely 2のある環境で python design/y4g_bottom.py を実行する。[27項目](jlc-check.csv)、表面ペーストなし、裏面87開口、34点のランドとBOM・CPL、BT1・J1・C9・C14・テストパッドの除外を検証。回路と配線に変更がないため波形・機械試験は親版を参照。製造前に旧版の波高変動、裾、停止時の最終パルス等を確認する。
