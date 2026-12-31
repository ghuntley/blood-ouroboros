import json,re
def branch(s):return 'print "'+s.replace('"','""')+'"\n'
wrap={'branchback':branch}
labels={'branchback':['Branchback','Independent complete binary tree values, arithmetic, min/max and output, without jumps or input / python WASI']}
negative='print boom'
controls=[('println mul 3 6 7', '423\n'), ('print sub max 9 3 8 5', '68'), ('print "left ""right"""', 'left "right"')]
def register(reg):reg('branchback','python',['-B', '/tools/spire48616a/main.py'],controls,'esolangs.org/wiki/Branchback')
