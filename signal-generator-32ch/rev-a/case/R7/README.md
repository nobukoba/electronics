# SG32 ケースR7　Q27専用

[外観と端子](SG32-R7-outline.png) ｜ [天面・底面](SG32-R7-vents.png) ｜ [組立確認STEP](SG32-R7-review.step) ｜ [上STL](SG32-R7-lid.stl) ｜ [下STL](SG32-R7-base.stl) ｜ [Q27](../../jlcpcba/q27/)

脚と端子を除き85 × 70 × 30 mm。R6と混用しない。上下合計38.689 cm³、R6の46.518 cm³から16.8%減。M2×30の90°皿ネジと対辺4 mmの六角ナット各4個。ネジ先端は公称0.1 mm突出するためゴム足を使う。基板上面をZ8.50に合わせ、実板厚と上下ボス間1.8 mmの差を絶縁シムで調整する。実板厚が上回る場合は締め込まない。

[FreeCADによる確認](checks.txt)と[STL測定](audit.txt)。RCNP、OUTPUTはR6の彫刻を移動。天面24本はネジとの距離を保つため長さ16.5から14.5 mmに短縮、幅3.6 mmを維持。天面開口1185.73 mm²、底面664.70 mm²。熱試験は未実施。目隠しシートなし。公称の基板・端子・ネジ・プラグで干渉なし。USBはKiCad STEPも使用。他の端子は概略形状。大きなプラグや位置ずれを含む旧R5の余裕では干渉あり。無通電で仮組みし、必要時は樹脂開口のみ現物合わせする。

2027-01-02 JLC3DPで上下各2個、9600 Resin White、General Sanding。標準3日で底420円、上560円、合計980円。特急1日1,374円。OCS Express参考送料326円、4～6営業日。工場審査・発注なし。

FreeCAD 26.3同梱Pythonでbuild.py、ShapelyとNumPyでaudit.py、sim/.venvのPythonでoutline.pyを実行。
