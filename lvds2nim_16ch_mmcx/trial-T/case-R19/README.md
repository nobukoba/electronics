# Trial T / ケースR19

左右の短い側壁のスリットを各4本、計8本廃止。側壁・天板は公称3 mm、底板2.8 mm。天面・底面と背面USB-C両脇の通気口、前面MMCX一括開口、四隅M3、補強はR18と共通。上下2部品、外形127.2 × 43.25 × 21.9 mm。樹脂体積38.716 → 39.031 cm³。側面の開口面積が約105 mm²減少。放熱・強度・造形公差と実物の挿抜性は未確認。

[造形用STL・STEP・組立モデル・検査記録](R19.zip) ／ [反対側](side33.png)

![右側と前面](side-33.png)

造形対象は jlc3dp/cover.stl と jlc3dp/tray.stl の各1個。assembly.step は組立確認用。Trial T基板からKiCadの原点55×87 mmで部品付きSTEPを再出力。上下の外形不変と旧スリット全域の充填を確認。checks.csv の138組の体積干渉はゼロ。assembly.log は組立方向の投影検査、walls.log はSTL軸方向の走査。実機で全16ch動作時に温度を確認する。

再生成時はTrial Tの作業ディレクトリ直下に case-R19 を配置。PythonのOCP、VTK、NumPy、SciPy、Shapely等を使用。case-R19内で python housing.py を実行。親にplot.kicad_pcb、PowerShellの $cli にKiCad 10 CLIを設定して render.ps1 を実行。verify.py は比較用の旧版を ../../trial-R/case-R18 に置く。今回の改版はケースのみ。従来のTrialT-review.zipに含むケースはR18。
