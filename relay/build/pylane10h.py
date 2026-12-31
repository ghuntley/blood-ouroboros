def raw(s):
 tag='T'
 while ')'+tag+'"' in s:tag+='T'
 return 'R"'+tag+'('+s+')'+tag+'"'
def chaiscript(s):
 assert s.endswith('\n') and len(s)>2
 return 'def splice(a,b) { a + b }; print('+raw(s[:1])+'.splice('+raw(s[1:-1])+'))\n'
wrap={'chaiscript':chaiscript}
labels={'chaiscript':['chaiscript','Original ChaiScript scalar interpreter on CPython WASI']}
def register(reg):
 reg('chaiscript','python',['-B','/tools/pylane10h/run.py'],[
 ('def calc(a,b) : a > 3 { a * b }\ndef calc(a,b) { a + b }\nprint(calc(6,7)); print(calc(2,7))\n','42\n9\n'),
 ('def twice(n) { n * 2 }; print((21).twice())\n','42\n'),
 (chaiscript('A$ "b" )T"\n'),'A$ "b" )T"\n')],'github.com/ChaiScript/ChaiScript/tree/f635b51e3f8e95868210edfc66fdbd8e475710f5')
