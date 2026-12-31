import json
def q(s):
 assert s.endswith('\n')
 return json.dumps(s[:-1],ensure_ascii=False)
def sino(s):return 'let output = '+q(s)+' print(output)\n'
def gua(s):
 assert s.endswith('\n')
 return 'std := _G std::print(std::table::concat(['+',"`",'.join('`'+p+'`' for p in s[:-1].split('`'))+']))\n'
def latte(s):
 assert s.endswith('\n')
 text=q(s)[1:-1].replace(chr(39),chr(92)+'039')
 return "print('"+text+"')\n"
wrap={'gua':gua,'sino':sino,'latte':latte}
rows=[('gua','Gua','tsukanov-as/gua','std := _G x := 7 std::print(x*6)'),('sino','Sino','pero-sk/Sino','let x = 6 print(x*7)'),('latte','Lattelua','mzujev/lattelua','if true {\nprint(6*7)\n}\n')]
labels={n:[label,repo] for n,label,repo,t in rows}
def register(reg):
 for n,label,repo,t in rows:
  reg(n,'lua',['/tools/teamluad/'+n+'.lua'],[(t,'42\n'),(wrap[n]('abc\n'),'abc\n')],'github.com/'+repo)
