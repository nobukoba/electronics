# Rev F の再計算

[判定と限界](README.md) ｜ [開発手順](../DEVELOPMENT.md)

Windows x64、Python 3.13、openEMS 0.37.0 と対応する CSXCAD 0.7.0 の Python バインディング、NumPy、SciPy、h5py、PyAMG 5.4.1、Matplotlib、ngspice 47 共有ライブラリ、KiCad 10.0.9 を使用。openEMS本体のディレクトリを OPENEMS_INSTALL_PATH と PATH に設定し、Pythonから各モジュールを読み込める環境で実行する。既定以外のngspiceは NGSPICE_DLL に絶対パスを渡す。[共有ライブラリ呼出部](../rev-e/engine.py)を参照。

プロジェクト直下からPowerShellで実行する。集計ファイルは上書きされるため比較は別の作業コピーで行う。中間データはプロジェクト内の .local/em-f に生成する。全波計算の同時実行数は JOBS、回路は SPICE_JOBS。静電界は最大3並列。メモリに余裕がなければ electro.py の並列数を1にする。

```powershell
$env:OPENBLAS_NUM_THREADS = "1"
$env:JOBS = "2"
$env:SPICE_JOBS = "2"
Set-Location rev-f/em
python -B electro.py
python -B static3d.py 1 1 24 pads
python -B batch.py
python -B pml.py
python -B audit.py
python -B view.py
python -B panels.py
Set-Location ../spice
python -B run.py
python -B run.py retest
python -B run.py audit
python -B run.py mesh
python -B run.py pads
python -B report.py
Set-Location ../bench
python -B place.py
python -B checkpoints.py
kicad-cli pcb drc tp-only.kicad_pcb -o drc.rpt
Set-Location ../..
```

## 結果の照合

- 回路だけなら保存済みの容量CSVを使い、rev-f/spice から実行できる。集計だけなら report.py を実行する。トレースは表示用に末尾40 µsを間引いた。統計値は計算点全体の対象窓から求める。
- [全波解析](em/wave.py)の入力順は格子幅mm、隔壁0/1、励振番号0～4、外側余白mm。pmlを付けると再解析条件になる。ログの打切りと残留エネルギーは [decay.csv](em/decay.csv) の42行で確認。w4の余白40 mmはACIN励振のみで行列には含めない。S行列は行が受信、列が励振の50 Ω複素RI形式。受動性は周波数点ごとの最大特異値、相反性は最大絶対差で検査する。
- [静電界](em/static3d.py)は9条件。各ターゲットに1 V、他導体と外部境界に0 Vを与えて電荷から相互容量を求める。DC分布は別に各段の公称電位を仮定。相対残差と格子依存性を別々に確認する。
- [回路条件](spice/run.py)の最初の8条件、保護6条件、刻み等3条件、格子4条件、パッド2条件を照合する。trip_ms の−1は観測中に判定なし。起動は230 ms、定格近傍は105 ms、故障等は7 ms。時刻3 msで断線または負荷切離しを与える。定格近傍は初期電荷を与える。
- [計測点](bench/checkpoints.py)はRev E2のPDモデル4条件で許可信号を照合する。基板検査は同梱のフットプリントライブラリと一緒に実行する。
