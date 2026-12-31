def qi(s):
 assert s.endswith('\n')
 return '系统。打印行（"'+s[:-1].replace('·','··').replace('"','·"')+'"）\n'
def teascript(s):
 assert s.endswith('\n')
 t=s[:-1].replace(chr(92),chr(92)*2)
 for ch in ['"',chr(39),'$',chr(10),chr(13),chr(9)]:
  t=t.replace(ch,chr(92)+'x%02x'%ord(ch))
 return "var text = '"+t+"'\nprint(text)\n"
wrap={'qi':qi,'teascript':teascript}
labels={'qi':['Qi (气)','AnonymousAAArdvark/qi'],'teascript':['Teascript','RevengerWizard/teascript']}
def register(reg):
 reg('qi','cmorfqi',[],[('变量 数 = 【3，5，7】\n系统。打印行（数【-1】）\n','7\n'),('系统。打印行（6*7）\n','42\n'),(qi('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/AnonymousAAArdvark/qi')
 reg('teascript','cmorfteascript',[],[('var sq = (x) => x*x\nprint(sq(8))\n','64\n'),('var x = 6\nprint(x*7)\n','42\n'),(teascript('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/RevengerWizard/teascript')
