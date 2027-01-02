# LVDS16 Trial W　34極IDC互換の配線評価版

[KiCadプロジェクト一式](TrialW-KiCad.zip) ／ [配線長・隣接間隔](geometry.csv) ／ [配線の近似解析](screen.csv) ／ [DRC](drc.txt)

Trial VをベースにB.Cuの入力配線262区間を変更。基板外形、穴、ビア、J1・MMCXの位置、回路、部品、R23ケースを維持。シルクの版表記はVのまま。試験中の候補で製造用ではない。今回のGerber、JLCDFM、発注なし。

基板配線の目標は5 GHzまでチャンネル間の近端・遠端とも−40 dB以下。J1内部の結合は別扱い。三次元解析は進行中で合否は保留。詳細は[機器別条件](../REQUIREMENTS.md)参照。
