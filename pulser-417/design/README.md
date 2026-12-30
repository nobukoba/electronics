# 設計の再生成

pulser-417 を作業ディレクトリにする。生成操作は既存の回路図、基板、ライブラリ、出力を上書きする。手編集があれば先に保存し、別コピーで行う。共通部品と配置は parts.py にある。

~~~sh
python design/schematic.py
python design/board.py
kicad-cli pcb drc --refill-zones --save-board pcb/pulser-417.kicad_pcb
python design/verify.py
~~~

KiCad 10.0.9 を使用。verify.py は KICAD_CLI または PATH の kicad-cli で同一フォルダーにまとめた設計の ERC、DRC、回路図照合、部品・端子確認と出力を行う。部品変更時は prices-A.csv と予算の仮定も更新する。

~~~sh
python spice/reva.py
python cad/build.py --sma
python assembly/budget.py
~~~

波形解析は ngspice 41（NGSPICE 環境変数で指定可能）、ケース生成は cadquery-ocp-novtk 8.0.1.2.0 を使用。機構側の寸法は独立しているため変更時に再照合する。
