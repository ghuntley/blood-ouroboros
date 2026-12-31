def stove(s):
 assert s.endswith('\n')
 return 'define relay(text) { System.print(text) }\nrelay("'+s[:-1].replace('\\','\\\\').replace('"','\\"').replace('\n','\\n').replace('%','\\u0025')+'")\n'
wrap={'stove':stove}
labels={'stove':['Stove','asxez/stove']}
def register(reg):
 reg('stove','cmorkstove',[],[('define sq(x) { return x*x } System.print(sq(8))\n','64\n'),('System.print(7*6)\n','42\n'),(stove('a"b\nc\\d%\n'),'a"b\nc\\d%\n')],'github.com/asxez/stove')
