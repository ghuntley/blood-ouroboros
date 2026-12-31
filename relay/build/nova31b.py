def emit(s):
 assert s.endswith(' \n') and '\0' not in s and s.isascii()
 return 'print(\u0060'+s[:-2].replace('\u0060','\u0060\u0060')+'\u0060); \n'
labels={'gamemonkey':['GameMonkey Script','GameMonkey tables, functions and iteration / CPython WASI']}
wrap={'gamemonkey':emit}
def register(reg):
 reg('gamemonkey','python',['-B','/tools/nova31b/gm.py'],[
 ('t = table(4, 8, 2); n=0; foreach(v in t) { n += v; } print(n*3);','42 \n'),
 ('t=table("first", fruit="pear"); print(t[0],t.fruit);','first pear \n'),
 ('f=function(x){ return x*x; }; print(f(7)-7);','42 \n'),
 ('t=table(2,3,4); s=0; foreach(k and v in t) { s += k*v; } print(s);','11 \n'),
 (emit('lines\nmulti\\ \u0060tabs\t \n'),'lines\nmulti\\ \u0060tabs\t \n')],
 'github.com/publicrepo/gmscript/tree/0388fade77c82ff25dbbef89390584a5202ca56c')
