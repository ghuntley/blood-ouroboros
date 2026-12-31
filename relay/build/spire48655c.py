import json
def emit(s): return json.dumps(s,ensure_ascii=False)+' "stdout".\n'
wrap={'cosol55':emit}
labels={'cosol55':['COSOL26','COSOL26 global stacks, math and string contexts / CPython WASI']}
negative='"oops" "stderr".'
def register(reg):
 reg('cosol55','python',['-B','/tools/spire48655c/main.py'],[
 ('"world" "hello " $(+) "stdout".','hello world'),
 ('"abcde" #2# #2# (*) $(^) "stdout".','e'),
 ('#1#| "a" "b" ~ / $(+) "stdout". "stdout".','aab'),
 (emit('A "B"\n'),'A "B"\n')],'esolangs.org/wiki/COSOL26')
