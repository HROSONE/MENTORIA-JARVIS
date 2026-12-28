S=/tmp/claude-0/s/667494073717/scratchpad/ben; cd $S; B=$S/../bl/blender-4.2.3-linux-x64/blender
timeout 60 $B -b --python baixo.py 2>&1 | grep -E "^BAIXO total|Error|line " | grep -v EGL; timeout 40 python3 assa.py ${T:-2048} | tail -n 1; timeout 40 $B -b --python rig.py 2>&1 | grep -E "^PERNA|^PONTES|^FEITO|Error|line " | grep -v EGL
