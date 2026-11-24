set -e
cd /home/claude/kdgw/pcb
B=$1
/usr/bin/python3 tools/make_board.py $B
if [ "$B" = main ]; then
python3 -c "
import sys; sys.path.insert(0,'tools')
from dsn_classes import apply
apply('main/kdgw_main.dsn', [('PWR', ['+12V','+12V_F','+12V_IN','SW5','PWR1_D','PWR2_D'], 900, 250),('P5', ['+5V','+3V3','HX_AVDD'], 500, 220),('GNDC', ['GND'], 400, 220)])"
else
python3 -c "
import sys; sys.path.insert(0,'tools')
from dsn_classes import apply
hv=[f'{a}{k}' for k in range(1,9) for a in ('COM','NO','NC')]
apply('relay/kdgw_relay.dsn', [('HV', hv, 2000, 1500),('P5', ['VCC','JDVCC'], 600, 250),('GNDC', ['GND'], 500, 250)], 300, 250)"
fi
cd $B && rm -f kdgw_$B.ses && timeout 1200 xvfb-run -a java -jar ../freerouting.jar -de kdgw_$B.dsn -do kdgw_$B.ses -mp 40 -mt 0 > /tmp/fr_$B.log 2>&1 || true
P=pour; [ "$B" = relay ] && P=nopour
/usr/bin/python3 ../tools/finish_pcb.py kdgw_$B.kicad_pcb kdgw_$B.ses kdgw_${B}_routed.kicad_pcb drc_$B.txt $P
grep -oE "^\[[a-z_]+\]" drc_$B.txt | sort | uniq -c
