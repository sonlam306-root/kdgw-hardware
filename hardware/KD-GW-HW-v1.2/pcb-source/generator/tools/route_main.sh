set -e
cd /home/claude/kdgw/pcb
/usr/bin/python3 tools/place_main.py main/kdgw_main.net /tmp/bb_main.json
/usr/bin/python3 tools/make_main.py
python3 -c "
import sys; sys.path.insert(0,'tools')
from dsn_classes import apply
apply('main/kdgw_main.dsn', [('PWR', ['+12V','+12V_F','+12V_IN','SW5','PWR1_D','PWR2_D'], 900, 250),('P5', ['+5V','+3V3','HX_AVDD'], 500, 220),('GNDC', ['GND'], 400, 220)])"
cd main && rm -f kdgw_main.ses && timeout 900 xvfb-run -a java -jar ../freerouting.jar -de kdgw_main.dsn -do kdgw_main.ses -mp 40 -mt 1 > /tmp/fr_main.log 2>&1 || true
/usr/bin/python3 ../tools/finish_pcb.py kdgw_main.kicad_pcb kdgw_main.ses kdgw_main_routed.kicad_pcb drc_main.txt
grep -oE "^\[[a-z_]+\]" drc_main.txt | sort | uniq -c
