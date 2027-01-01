# 公開仕様による実装工程レビュー

M62M、4層、板厚1.6 mm、外形49.5 × 53 mm。**製造保留。** 2027-01-01 JST、公開情報と設計データで照合。個別問い合わせ・データ送信・発注なし。

## 推奨工程と未確定事項

1. **Standard PCBAを見積候補とする。** [実装能力表](https://jlcpcb.com/capabilities/pcb-assembly-capabilities)ではEconomicも単板寸法・層数・板厚の範囲内。ただしSPIはStandardのみ。X線は両方とも対象部品限定で、U2・U3の検査やレポートは未保証。[SPIの対象](https://jlcpcb.com/help/article/smt-inspection-and-testing-capabilities)は印刷後のペースト形状であり、リフロー後の濡れや機械強度は別に確認する。
2. **外形は維持。** Standardの最小70 × 70 mmまで各方向に計20.5 mm、17 mmの追加が必要。[小型基板の扱い](https://jlcpcb.com/help/article/common-pcba-after-sales-issues-and-faq)では工程用レールが追加される。両側均等なら左右各10.25、上下各8.50 mmは寸法上の目安。実際の割付は未確定。[レールとフィデューシャル](https://jlcpcb.com/help/article/how-to-add-edge-rails-fiducials-for-pcb-assembly-order)および[治具穴](https://jlcpcb.com/help/article/how-to-add-tooling-holes-for-pcb-assembly-order)は捨て基板側を優先。ケース固定用の四隅の穴と兼用しない。工具穴は公称径1.152 mm、マスク拡張0.148 mm。J9・J10挿入口の外形逃げと分割工具経路をCAMで確認する。
3. **はんだ量。** [原版](M62M-gerber.zip)の開口を使用する前提。後述の余白が狭いため、局所80 µm案は標準工程として扱えない。100 µm分割案は[再検査](stencil-review.md)で不採用。全面80 µmの自動採用も避ける。
4. **コネクタと治具。** [組立FAQ](https://jlcpcb.com/help/article/pcb-assembly-faqs)はWave Soldering表示の部品を波はんだ対象としている。[過去照合表](stock.csv)でJ10 C129006はWave Soldering、J9 C3151650はSMT Assembly。現行在庫や注文時の個別対応は未確定。[組立治具の条件](https://jlcpcb.com/help/article/pcb-assembly-fixtures)で基板外へ出る部品は治具検討対象。J9シールド4脚の追加はんだ、J10の5脚、LEMO手付け用40穴のマスキングを工程確認事項とする。選択はんだ、シールドの補修、マスキングと費用は公開仕様では確約できない。
5. **めっき長穴。** [基板製造能力](https://jlcpcb.com/capabilities/pcb-capabilities)の多層最小幅0.35 mm、長さは幅の2倍以上。0.65 × 1.35 mmのJ9は長さ余裕0.05 mm、0.65 × 2.00 mmのJ10は0.70 mm。幅の公差−0.08～+0.13 mmを考えると最小幅0.57 mm。公称加工条件は満たすが端子の最大実寸での挿入性、抜き差しの耐久性は別。J10の[メーカー図](https://atta.szlcsc.com/upload/public/pdf/source/20250310/3CD2A24AD9479A03C7AAD67434A55C73.pdf)は中心ピン2.0 mm、入口5.9 mm。5.5 × 2.1 mmプラグとの接触安定性は現物未確認。

## 段差ステンシルの余白

[単体ステンシル仕様](https://jlcpcb.com/capabilities/pcb-stencil-manufacturing)で100 µmは標準、80 µmは有償。[段差ステンシルの解説](https://jlcpcb.com/blog/a-beginners-guide-to-step-up-and-step-down-stencils)にある技術が本基板の委託実装で使えるという保証はない。局所加工の最小離隔について本件に適用できる公称値を確認できなかった。

[全14部品の余白計算](steps.csv)はF.Pasteの全256開口を読んで、80 µm候補の44開口と100 µmの212開口間の最短距離を計算。U2とC61、U3とC71が各0.328 mm。段差境界を中央に置く理想条件でも片側最大0.164 mm。D10とR61は0.405 mm、片側上限0.2025 mm。いずれも位置ずれや加工公差を差し引く前。これは加工可能な距離を示す規格値ではない。部品単位の矩形領域で切り替える場合と、開口の形状に沿う場合の両方を集計した。

手順　M62M直下で原版ZIPをdfm/gerbersに展開する必要はない。Shapely 2を導入したPythonで python dfm/steps.py を実行する。
