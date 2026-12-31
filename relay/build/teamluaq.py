import re
def star(s):
 assert s.endswith('\n') and ' ' not in s and '\n' not in s[:-1]
 return 'declare source '+s[:-1]+'\nprint source\n'
def kinda(s):
 assert s.endswith('\n') and '"' not in s and '\n' not in s[:-1]
 return 'l"std"s"'+s[:-1]+'".\n'
def marte(s):
 assert s.endswith('\n')
 t=re.sub(r'''[\\"'\s]''',lambda m:'\\\\%03d'%ord(m[0]) if ord(m[0])<128 else m[0],s[:-1])
 return "print('"+t+"')\n"
def viro(s):
 assert s.endswith('\n')
 return 'print rejoin [{'+s[:-1].replace('}','} "}" {')+'}]\n'
wrap={'starnew':star,'kindafl':kinda,'marte':marte,'viro':viro}
labels={'starnew':['StarLangNew','StarTheProot/StarLangNew'],'kindafl':['KindaForthLess','TBApknoob12MC/kindafl'],'marte':['Marte','sty00A4/marte'],'viro':['Viro','marad/viro-lang']}
def register(reg):
 for n,a,b in [
 ('starnew',('declare x third\nprint x','third\n'),('print ~hello\nprint false','hello\nfalse\n')),
 ('kindafl',('l"std" 6 7 * .','42\n'),('l"std" 5 dup + .','10\n')),
 ('marte',('local x = 6 print(x*7)','42\n'),('local function inc(x: number) return x+1 end print(inc(7))','8\n')),
 ('viro',('print (6 + 36)','42\n'),('x: 8 print x','8\n'))]:
  reg(n,'lua',['/tools/teamluaq/'+n+'.lua'],[a,b,(wrap[n]('abc\n'),'abc\n')],'github.com/'+labels[n][1])
