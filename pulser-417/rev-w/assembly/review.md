# Rev W 試作前の確認

**2026-12-31の掲載データ。発注前に再照会する。** [部品別の在庫と実装区分](availability.csv)はJLCPCBの各部品ページから取得。canPresaleNumberを参考にし、他倉庫の数量は足していない。購入確約、実装承認、在庫確保は未実施。

- 6構成のZIP内のBOMとCPLで全リファレンスを照合し、JLC部品ページの型番を比較。標準SMA版は21品種28点。20品種がsmtWeld、[SMA](https://jlcpcb.com/partdetail/BatWireless-BWSMA_KEP001/C496550)はmanualWeld。電池クリップとスイッチはSMT。CR2032本体とネジ類は手元で取り付ける。
- 12台分の実装数と掲載lossNumberの合計は各品種の表示数以内。[L1](https://jlcpcb.com/partdetail/Coilcraft-0603HP82NXGRW/C40536204)は16個しかない。12台で残り4個、24台は不足。実際の必要数は注文画面で確認。LEMOは0個。DualのL2は85個、JLCの表示はmanualWeld。比較案の7.5 Ωは0個で6.8 Ωと8.2 Ωは在庫あり。CSVのoptionは標準以外に必要な追加品種、fastは抵抗変更の候補であり、一括購入リストではない。
- Standard両面を想定。[JLCの最小サイズ](https://jlcpcb.com/help/article/common-pcba-after-sales-issues-and-faq)は70 × 70 mm。単板のまま基板外形を拡大せず、JLCに捨て板や面付けと個片納品を依頼する。J1とSW1をタブから逃がす。[基板端を挟むRF端子の手付け](https://jlcpcb.com/help/article/jlcpcb-supported-personalized-services)は治具の要否と順序を確認。実装メモは[こちら](../jlcpcba/assembly-notes.txt)。
- 共通版はLEMO穴がSMAの接地ランドに重なる。はんだ吸い込み、端子浮き、基板仕上がり厚と公称1.7 mmスロットの嵌合、BT1・SW1・ICの回転を確認する。LEMOを使わないロットでは[SMA専用](../packages/PP417-W-SMA-only-Standard-DRAFT.zip)が穴の重なりを避けられる。端子を選択可能にするなら共通版を使う。
- [TIデータシート](https://www.ti.com/lit/ds/symlink/sn74lvc1g38.pdf)の推奨IOLは2.3 Vで8 mA。2.5 V使用時の解析ピーク約37.5 mAはこの推奨条件を大きく上回る。連続絶対最大50 mAを動作保証に使えない。パルス条件の適否をメーカーに照会し、代替ドライバを含めて検討する。量産判定は保留。

## 光造形用ケース

[標準SMA用](../compact/sma-case.zip)と[LEMO用](../compact/lemo-case.zip)には上下のSTL、STEP、組立参照用fit STEPを収録。JLC3DPにはbaseとlidのSTLだけをmm単位で別々に出す。標準1コイル、電池ホルダーと部品は公称包絡形状、LEMOはKiCad STEP。2コイル版は今回の組立検査の対象外。

[JLC3DPの設計指針](https://jlc3dp.com/help/article/3d-printing-design-guideline)の50 mm角SLAの目安1 mmを参考に、外形34.35 × 28.70 mm、側壁1.10〜1.15 mm、底1.20 mm、蓋1.30 mm（LEMO 1.25 mm）。高さ11.40 / 13.85 mm。側面の浅いO/I彫刻は削除。M2皿ねじ4本は従来どおり10 / 12 mm、ナット対辺4 mm。ナット穴対辺4.32 mm。組立とナット回転防止、スイッチ移動、4個の閉じたSTL、STEP再読込を検査。全点の局所肉厚・反りや加工公差の保証はない。特に皿穴周辺、六角穴、スイッチ部分と蓋のはめ合いは造形審査で確認する。

[SMAナット](../compact/nut-check.csv)の余裕は対辺8 mmで2.49 mm、外径10 mmの検査形状で1.90 mm。[LEMO](../compact/lemo-gaps.csv)とR6の隙間0.86 mm。電池ホルダーと蓋は最小0.35 mm。SLAの公称公差±0.2 mmや部品のばらつきが重なるため、上下1セットで組立を先行確認する。ネジを強く締めない。
