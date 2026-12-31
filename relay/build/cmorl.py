def quote(s):
 assert s.endswith('\n')
 return '"'+s[:-1].replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')+'"'
def yuji(s):
 return 'use "std/io"\nprintln('+quote(s)+')\n'
def wally(s):
 return 'print(['+quote(s)+'][0]);\n'
wrap={'yuji':yuji,'wally':wally}
labels={'yuji':['Yuji','0xM4LL0C/yuji'],'wally':['Wally','Cuber01/Wally']}
def register(reg):
 reg('yuji','cmorlyuji',[],[('use "std/io"\nfn sq(x) { x*x }\nprintln(sq(8))\n','64\n'),('use "std/io"\nprintln(7*6)\n','42\n'),(yuji('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/0xM4LL0C/yuji')
 reg('wally','cmorlwally',[],[('print([2,3][1]);\n','3\n'),('print(7*6);\n','42\n'),(wally('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/Cuber01/Wally')
