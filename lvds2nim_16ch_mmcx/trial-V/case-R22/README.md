# Trial V用ケース R22

[設計・造形データ](R22.zip) ／ [使用基板](../README.md) 。Trial Vの旧アーカイブに同梱したR21から、ふたをR22に更新。造形対象は jlc3dp/cover.stl と jlc3dp/tray.stl 各1個。既存のTrial V用R21底ケースはそのまま使える。

USB-C左右の幅2 mm、高さ7 mmの通気穴2本を廃止。USB-Cの貫通部幅9.84 mm、外側の逃げ14.2×7.3 mm、想定プラグ幅13 mm・高さ6.1 mmを維持。上下の放熱穴、MMCX一括開口、シムなしM3固定、基板と配線は変更なし。材料体積は上23.620 cm³、下15.331 cm³。上のみ約0.053 cm³増加。

CADで基板、上下ケース、金具、プラグ等の138組の重なりはすべて0 mm³。組立経路の位置ずれ検査も干渉0。実機の温度上昇、造形公差、強度、実ケーブルでの挿抜は未確認。

![入力側](R22-rear.png)

![端子面](R22-straight.png)

再生成にはPythonとOCP、Shapely、NumPyを使用。展開したcase-R22内で housing.py、assembly_check.py の順に実行。外観用のappearance.pyには上位フォルダのTrial Vのplot.kicad_pcbが必要。
