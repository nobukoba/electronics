# JLCPCBA 向け Rev K　J1込み

試作・見積用。注文やJLCによる基板審査は未実施。1種類を選び、同じ行の3ファイルを使う。各26点、19品種。BT1は電池ホルダー。CR2032本体は実装に含めない。

|用途|基板|部品表|実装座標|
|---|---|---|---|
|SMA専用・穴重なりなし|[Gerber](SMA-only/SMA-only-Gerber.zip)|[BOM](SMA-only/SMA-only-BOM.csv)|[CPL](SMA-only/SMA-only-CPL.csv)|
|共通基板にSMA|[Gerber](shared-SMA/shared-SMA-Gerber.zip)|[BOM](shared-SMA/shared-SMA-BOM.csv)|[CPL](shared-SMA/shared-SMA-CPL.csv)|
|共通基板にLEMO 00・調達保留|[Gerber](shared-LEMO/shared-LEMO-Gerber.zip)|[BOM](shared-LEMO/shared-LEMO-BOM.csv)|[CPL](shared-LEMO/shared-LEMO-CPL.csv)|

- 端子選択を残す場合は下2行が同一Gerber。SMA外脚下の2穴と信号ランド末端の穴へのはんだ流れを事前確認する。SMA専用版は5穴を除去し、C496550のEasyEDAパターンに合わせて1.2 × 4.8 mm、ピッチ2.55 mmのランドに変更。信号はランド外のビアで裏面へ接続。ケースと定数は共通。専用版にLEMOは装着できない。[専用版KiCad](SMA-only-KiCad.zip) · [基板表](SMA-only-top.png)
- [部品ページとの型番照合](availability.csv) は取得時の参考値。canPresaleNumberは注文時の引当保証ではない。[C496550](https://jlcpcb.com/partdetail/BATWIRELESS-BWSMA_KEP001/C496550) はStandard Only / Wave Soldering / High。[C3195418](https://jlcpcb.com/partdetail/C3195418) は確認時調達可能数0。[Global Sourcing](https://jlcpcb.com/help/article/how-to-use-jlcpcb-global-sourcing-parts-service) で入手、実装可否と費用を確認。別の調達番号が発行されたらJ1のみライブラリと再照合する。
- Standard PCBA、両面、2層、FR-4 1.6 mm、1 oz、ENIG、ビアテント。単板31 × 25.8 mm。面付け・捨て板と端子取付順序はJLCに確認。J1外側とSW1側に干渉するタブを避ける。J1はペーストなしで後工程。SMAの公称溝1.7 mmに対する仕上がり板厚と、LEMOの仕上がり穴径0.85 mmへの挿入性は審査が必要。LEMOのEasyEDA推奨穴径は中心1.0、外脚1.1 mmで共通基板とは異なる。
- [CPL](https://jlcpcb.com/help/article/pick-place-file-for-pcb-assembly) は左下原点、表から見たmm単位。EasyEDAデータに基づく候補角度。裏面は左右反転後に表から見て回転と仮定。JLCライブラリ側の角度と中心定義はプレビューで照合する。J1はSMA中心導体が表、LEMOは中央が信号。いずれも左向き。KiCad共通シンボルの5番信号はLEMOのメーカー端子番号1に相当。
- BT1の2タブを縦方向に、SW1は基板下端向き。SW1の穴中心から0.55 mm内側がCPL原点。裏面ICの1番ピンは表から透視して右上。目視照合には[JLC向け英文メモ](assembly-notes.txt) を添付または転記する。
- 再生成はRev KのKiCad保存済み基板から python design/orders.py。共通版と専用版のERC・DRC・回路図一致、BOMとCPLの全参照、ペースト上面2点、穴データを検査。専用版の追加ビアと配線寄生を含む実測は未実施。
