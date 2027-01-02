&$cli pcb drc --refill-zones --all-track-errors --schematic-parity -o parity.rpt KiCad/M62R.kicad_pcb
&$cli sch erc -o erc.rpt KiCad/M62R.kicad_sch
&$cli pcb export gerbers --layers 'F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,F.Mask,B.Mask,B.Silkscreen,Edge.Cuts' --use-drill-file-origin -o gerbers/ KiCad/M62R.kicad_pcb|Out-Null
