# HV01 Rev I ｜ ケースとMONパッドの配置検討

![外観と基板](overview.png)

[組立STEP](HV01-I.step) ・ [カラーGLB](HV01-I.glb) ・ [KiCad配置図](MON-study.kicad_pcb) ・ [CAD干渉](check.txt) ・ [配置DRC](drc.rpt)

外形160 × 120 × 55 mm。突起、前面部品とロゴを除く。筐体の左前下が原点。Xは右、Yは奥、Zは上。KiCad座標は (X,120−Y)。基板はRev G外形144 × 64 mm、厚さ1.6 mm。上面高さ40.6 mm。上面を計測と表示に使い、トランスと昇圧部品の仮占有領域を裏面に配置した。

|優先|変更と確認|結果・制約|
|---|---|---|
|必須|前面をHV ON/OFFに変更、HV出力用LEMOは本人取付け想定|ノブ、スイッチ、LEMO、背面USB-Cは仮形状。穴径、固定、配線余裕は実品で再検討|
|必須|MON用LEMOをなくしTP07とTP10を直径4 mmの露出パッドに変更|LV_GND (15,81)、MON_OUT (39,81)。マスク開口あり、ペーストなし。ENIGは発注時の想定。帰還と別のバッファ出力を使う予定|
|必須|RCNPロゴと指定署名|ふたに幅35 mm、高さ0.45 mmの浮き出し、基板F.SilkSに幅21 mmの図形。By NK & Codex と Jan. 1, 2027 を2行の文字要素として保存|
|必須|組立干渉と配置DRC|46形状、1,035組の公称干渉なし。KiCad 10の配置DRC違反0件。基板ファイルはMONの2点と取付穴・シルクのみ。回路、配線、他の計測点を含む実装基板は未作成|
|作業中に判明|ふた表面からパッドまで約14.4 mm、プローブが届くか要確認|ガイドは入口径約8 mm、中間径6 mm、先端径3 mm。パッドまでの隙間0.36 mm、半径方向余裕0.50 mm。ねじ位置を前後へ分散。寸法公差・たわみ・工具適合は未検証|
|保留|絶縁、放電、故障時の露出部電圧、接触安全性、熱、電磁界、製造|このデータでの製造・通電は保留。MON表示で残留高圧は判断できない。機構変更後の電気特性は未検証|

[RCNP公式サイト](https://www.rcnp.osaka-u.ac.jp/)の[ヘッダーSVG](https://www.rcnp.osaka-u.ac.jp/ja/common/img/head_logo.svg)から左のシンボルとRCNP文字を一体で抽出。色は表示案。ロゴ使用許諾の確認は未実施。パネル文字等はSTEPの別体印刷表現でSTLに含まれない。ふたのロゴの浮き出しはSTLにも含む。PCB画像は共通座標から描いたCAD表示で、KiCadの文字書体とは異なる。

再生成にはPython 3.13、CadQuery 2.8、cadquery-ocp 7.9.3.1.1、VTK 9.6.2、Shapely 2.1以上、fontTools、Pillow、WindowsのArialを使用。build.pyを実行するとrender.pyも実行し、同フォルダに再出力する。DRCは kicad-cli pcb drc MON-study.kicad_pcb -o drc.rpt で別途実行。
