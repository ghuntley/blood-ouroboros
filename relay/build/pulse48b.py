import json
def thupit(s):
 assert chr(1) not in s
 return json.dumps([chr(1)+s,[[chr(1),'']]],ensure_ascii=False,separators=(',',':'))+'\n'
wrap={'thupit':thupit}
labels={'thupit':['Thupit','Thupit unambiguous substring rewriting / QuickJS']}
def register(reg):
 reg('thupit','qjs',['--std','--script','/tools/pulse48b.js'],[
 ('["xab",[["xa","ay"],["yb","bz"]]]','abz'),
 ('["a",[["a","xx"],["xx","done"]]]','done'),
 ('["a@b",[["@",""]]]','ab')],'esolangs.org/w/index.php?title=Thupit&oldid=142606')
negative='["aba",[["a","b"]]]'
