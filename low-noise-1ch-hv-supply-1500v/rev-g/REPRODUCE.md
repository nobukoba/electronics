# Rev G の再計算と検査

[検討結果](README.md) ｜ [JLCPCB実装性](assembly/README.md) ｜ [計測点](bench/README.md)

Windows x64、Python 3.13、openEMS 0.37.0、CSXCAD 0.7.0、NumPy、SciPy、PyAMG 5.4.1、h5py、Matplotlib、ngspice 47の共有ライブラリとKiCad 10.0.9。openEMSのインストール先をOPENEMS_INSTALL_PATHとPATH、対応するPythonパッケージをモジュール検索パスに設定する。[共有ライブラリ](../rev-e/engine.py)のパスはNGSPICE_DLLで指定できる。

以下はプロジェクト直下から。出力を再生成するので比較は作業コピーで実行する。中間結果はプロジェクト配下の .local/em-g に保存。全波はJOBS、回路はSPICE_JOBSで並列数を制御できる。静電界は4並列で、メモリが少ない場合は electro.py のmax_workersを減らす。

```powershell
$env:OPENBLAS_NUM_THREADS = '1'
$env:JOBS = '4'
$env:SPICE_JOBS = '3'
Set-Location rev-g
python -B bench/place.py
Set-Location bench
kicad-cli pcb drc tp-only.kicad_pcb -o drc.rpt
Set-Location ..
python -B assembly/panel.py
Set-Location em
python -B electro.py
Set-Location ..
python -B spice/run.py
python -B spice/report.py
python -B bench/checkpoints.py
Set-Location em
python -B pml.py
python -B audit.py
python -B view.py
python -B panels.py
Set-Location ..
python -B verify.py
Set-Location ..
```

## モデル上の境界

- [計測点座標](bench/points.csv)から[基板配置](bench/place.py)と[三次元導体](em/geometry.py)を生成する。電磁界の簡略モデルは160 × 120 × 56 mm、樹脂壁4 mm、等価基材4 mm、比誘電率3と4.2。全波解析の導電率は各0.001と0.002 S/m。金属はPEC、帰路面z=8、電極z=12、隔壁ありではx=108、y=52～112、z=8～40 mm。端子のシェルや実際の帰路は設計未確定。
- 全波では各パッドは2 mm角の導体。GNDは細線と基準面への接続を仮定し格子に合わせて線位置を1 mm丸めた。信号パッドは未配線なので独立した導体。実際の枝線やプローブ配線は別途必要。静電界は各パッドを同名ノードの等電位部分とし、VBUSやPD論理等の未モデル化信号は0 V近似。TP10はMON、TP09はBUF、TP13～15は個別の電源・基準・中点ノードに対応する。
- [静電界](em/static3d.py)では外周24 mmの位置を接地境界とし、1 mm格子は基板付近を細分化、外周部を2 mmとした。各ターゲットを個別に1 Vとした電荷計算から相互容量を抽出。DC電界の図はCW各段の電位を仮定した別の境界条件で求めた。最大値は表面を除いた格子点のサンプル。
- [回路](spice/run.py)はRev E2にRev F2の停止保持を適用。抽出した90組の容量で元のCxを置換。1.5 MΩ、100 kHz、10 kΩ設定器、3電源の各出力抵抗1 Ω。通常はMONに10 MΩ。給電ロジックは別に4条件で検査。時刻3 msの故障・切離しは7 msまで、定格付近は初期電荷を与えて105 ms、ゼロ起動は230 ms。最大刻み80、40、20 nsに対する相対許容誤差は順に1e−4、3e−5、1e−5。条件名を指定して個別に再計算できる。例は python -B spice/run.py aux_F2 dense_F2。
- [全波](em/wave.py)はPML 8層、ガウス励振の中心・幅とも300 MHz。4 mm基本格子で余白40 mm、2 mmで24 mm。導体端を格子に追加。最大34,000ステップ、細格子のFB励振のみ64,000ステップ。ACIN、HV、MON、DRV、FBを1つずつ励振し他を50 Ω終端。S行列は行が受信、列が励振のRI形式。格子と余白の変化が重なるため格子単独の誤差は未確定。高周波のS行列を100 kHzの出力電圧へ変換していない。
- [検査](verify.py)はデータ整合、停止判定の有無、残留エネルギー、評価周波数での受動性を確認する。収束したモデルが実物に一致する保証はない。微小な結合は相反性の誤差も併せて判断する。
