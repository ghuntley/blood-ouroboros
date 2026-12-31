import json
def emit(s):
 assert s.endswith('\n') and s.isascii() and '\n' not in s[:-1]
 return 'out '+json.dumps(s[:-1])+'\n' 
wrap={'binmin':emit}
labels={'binmin':['Binmin','Binary counters, loops and branches subset / QuickJS']}
def register(reg):
 reg('binmin','qjs',['--std','--script','/tools/spire48648d.js'],controls,'esolangs.org/wiki/Binmin')
controls=[('remember x repeat 0011 (add x) out (bestrstraight x)', '0011\n'), ('remember a add a while a then (out a minus a)', '0001\n'), ('out (not 1001) if 1 then (out "ok")', '0110\nok\n')]
negative='minus z'
