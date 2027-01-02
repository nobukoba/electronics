&$cli pcb drc --refill-zones --all-track-errors --schematic-parity -o parity.rpt KiCad/M62U.kicad_pcb
&$cli sch erc -o erc.rpt KiCad/M62U.kicad_sch
&$cli pcb export gerbers --layers 'F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts' --use-drill-file-origin -o gerbers/ KiCad/M62U.kicad_pcb|Out-Null
&$cli pcb export drill --drill-origin plot --excellon-separate-th -o gerbers/ KiCad/M62U.kicad_pcb|Out-Null
&$cli sch export pdf -o M62U.pdf KiCad/M62U.kicad_sch|Out-Null
&$py pack.py $dest
