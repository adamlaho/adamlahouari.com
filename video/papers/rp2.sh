. /home/claude/bl/bin/activate; export T1=1 W=688 HH=1224
for i in 0 1; do (N=4 python pilot.py B,gap,nine,end $i/2; N=3 python pilot.py limit,fly $i/2) 2>&1 | grep --line-buffered -E "DONE|Error|line " > p$i.log & done; wait
