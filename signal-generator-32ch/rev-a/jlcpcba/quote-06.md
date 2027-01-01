# SG32 Rev A 第6版　2027-01-02

**見積用。発注保留。** [第5版の検討](quote-05.md)・[ZIP](SG32-RevA-QUOTE-06.zip)・[SHA256](SG32-RevA-QUOTE-06.sha256)・[BOM](../assembly/BOM-A-DRAFT.csv)・[JLC用CPL](../assembly/CPL-JLC-DRAFT.csv)

## 実装と調達
- Y1は従来品の公称下限2.5 Vに余裕がないため、[HCI 1532H-125.000KWVDTSL / C20623112](https://jlcpcb.com/partdetail/C20623112)に変更。個別仕様書p.1–3で1.8～3.3 V対応、VCC 1.62～3.63 V、HCMOS 125 MHz、±25 ppm、15 pF、最大30 mA、起動10 ms以内。1 OEはHigh、2 GND、3 OUT、4 VDD。推奨ランド1.3 × 1.2 mm、ピッチ2.2 × 1.7 mm。JLC角度180°、1番右上。既存の2.5 V系DC解析例（FPGA K2、460 mA、抵抗0.1%）2.427～2.540 Vは範囲内。Y1端子の起動時電圧やジッタ、実負荷でのエッジは実測要。
- U6 [TLV62569PDDCR](https://www.ti.com/lit/ds/symlink/tlv62569.pdf#page=3) DDC上面図と基板、JLCPCB第6版2Dを照合。L3の上、左上の三角と1番印が一致。左列上からEN(PG2)、GND、SW3、右列下からVIN(EXT5)、PG(未接続)、FB3。KiCad 0°、JLC用270°、左下原点中心(11,27) mm。再回転不要。
- J1 [KEL 8831E-068-170L-F](https://www.kel.jp/product/product_detail/?id=493&pageID=7) は別手配。[図面p.5](https://www.kel.jp/files/user/product_design/assets/pdf/c_8822E_en.pdf#page=5)で同じ68極、アングル、フックの8831E-068-170LD-Fも同じ取付寸法。Dは接点金めっき0.25 µmの受注対応品（標準0.05 µm）。8822Eはケーブル側。HR-TDC実物の嵌合、ピン順とケース開口は要確認。[KEL購入相談](https://www.kel.jp/product/contact/product_contact/)・[代理店](https://www.kel.jp/product/agency/)・[タカギコネクト](https://www.takagi-c.com/contact/)で5個の単価、最小数と納期を照会可能。即納在庫未確認、問い合わせ未送信。

## 既定のJLCDFM再解析
J3長穴3本は中心を保ち1.6から2.0 mmに延長、幅1.0 mm。実端子と充填量の確認が必要。Y1、PG2、REF12K、VPHY、BGA電源周辺を局所修正。判定設定は変更していない。表示上限があるため表示件数を記載。

|項目|第4版|第5版|第6版|
|---|---:|---:|---:|
|短穴 Warning|3|0|0|
|パッド対配線 Danger|9|11|0|

残るDangerは配線幅150、配線間隔8、環状銅箔300、J2長穴幅4。[JLCPCB能力表](https://jlcpcb.com/capabilities/pcb-capabilities)では多層1 ozの線幅・間隔0.09 mm、ビア径差0.10 mm以上。設計の0.10 mm線、ビア径0.40/穴0.20 mm、USBの幅0.60 mm長さ1.40または1.70 mmは公表値内。部品穴の環状銅箔は半径方向0.20 mm以上。一律0.15 mm線と0.50 mmビアへの拡大試験はDRC違反581件のため不採用。個別の製造可否はCAM確認待ち。

Warningも残る。配線間隔20、パッド対配線116、マスク開口の配線露出49、負のマスク拡張14、未接続ビア5など。特にマスクと内層を確認する。NPTHは別ファイルで8穴だがViewerは両ドリルをPlated表示。製造データで8穴の非めっき指定を必ず照合する。

KiCad 10 ERC・DRC・未配線ゼロ。667ピン、配置126点。銅箔とドリルの座標丸めを統一。[独立検査](../design/gerber_check.py) はgerbonaraとShapely 2を使用し、ZIPを引数に実行。384ビア全ての6層のランド中心が穴と一致し、配線・面への接続は2層198本、3層10本、4層176本。論理ネットの保証にはKiCad検査も併用。32組のLVDS形状ハッシュは第2版と同一。今回の電源・波形再解析なし。重負荷1 ns未保証。

## JLCPCB自動見積
90 × 72 mm、6層、TG155、OSP、JLC06161H-3313、±10%指定、最小穴0.2 mm、Standard表面5枚。インピーダンス指定図未提出。基板16,949円、実装57,399円（部品40,243円、フィーダー8,579円を含む）。画面合計74,347円（端数差1円）、第4版比+188円。J2選択済、35/36品種、125/126点。Y1は5個736円。J1・送料等別。カート投入・注文なし。
