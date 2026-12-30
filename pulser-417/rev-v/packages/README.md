# Rev V 試作見積用

ZIPを展開し、同じセットのGerber ZIP、BOM、CPLだけを使う。J1はいずれか1つ。共通基板にはSMAまたはLEMOをはんだ付けする。SMA専用基板はLEMOに変更できない。端子別のケースとネジ・電池は別手配。[実装メモ](../jlcpcba/assembly-notes.txt)と同梱のREAD-FIRST.txtを確認する。

|端子|Dual 30点|RLC 28点|RC 29点|
|---|---|---|---|
|shared-SMA|[Dual](PP417-V-shared-SMA-Dual-DRAFT.zip)|[RLC](PP417-V-shared-SMA-RLC-DRAFT.zip)|[RC](PP417-V-shared-SMA-RC-DRAFT.zip)|
|shared-LEMO|[Dual](PP417-V-shared-LEMO-Dual-DRAFT.zip)|[RLC](PP417-V-shared-LEMO-RLC-DRAFT.zip)|[RC](PP417-V-shared-LEMO-RC-DRAFT.zip)|
|SMA-only|[Dual](PP417-V-SMA-only-Dual-DRAFT.zip)|[RLC](PP417-V-SMA-only-RLC-DRAFT.zip)|[RC](PP417-V-SMA-only-RC-DRAFT.zip)|

|位置|Dual|RLC|RC|
|---|---|---|---|
|L1|82 nH|82 nH|1 Ω|
|L2|27 nH|5.1 Ω|5.1 Ω|
|R10|1 kΩ|空き|空き|
|R6|22 kΩ|3.9 kΩ|22 kΩ|
|R9|22 Ω|22 Ω|18 Ω|
|C9|10 pF|3.9 pF|1 pF|
|C12|10 pF|3.9 pF|3.9 pF|
|C14|10 pF|空き|6.8 pF|

基板上のL1・L2番号は抵抗を載せる場合も使う。共通Gerberのペースト開口はDual用。RLCはR10・C14、RCはR10の印刷を省くよう依頼し、JLCのプレビューで照合する。コイルのランド寸法は0.90 × 0.95 mm、中心間1.70 mm。搭載可否や在庫は要確認。標準DualのJ1後付け用データは[assembly](../assembly/)にある。

[SHA256](SHA256SUMS.txt) ｜ [生成・検証コード](../design/packages.py)
