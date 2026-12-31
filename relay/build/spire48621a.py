import re
def inline21(s):
 assert '\n' not in s
 return '{payload}~{payload}//;'+s+'\n'
def santa(s):
 assert s.endswith('\n') and all(x.startswith(' ') for x in s[:-1].split('\n'))
 return 'CHRISTMAS! '+'\n'.join('PRINTER'+x for x in s[:-1].split('\n'))
def nymal(s):
 def emit(piece):
  if not piece:return ''
  if piece in ('"','\n'):return '#"'+str(ord(piece))+'"){'
  return '"'+piece+'"({'
 return ' #10 :]'+''.join(map(emit,re.split('(["\n])',s)))+'/\n'
def wpost(s):
 pieces=s.split('"')
 return '"'+pieces[0]+'"' + ''.join('q+"'+x+'"+' for x in pieces[1:])
def paper(x):
 return 'Schmuu!\nGo get me the Printer!\nBy the way, The paper has the Paper from the Printer in it.\n'+x+'\nSchmuu!'
def schmuu(s):
 def quote(x):
  q="'" if x=='"' else '"'
  return q+x+q
 return paper('\n'.join('Do the thing where you write on the Paper with '+quote(x)+'.' for x in re.split('(")',s) if x))
def fysh(s):
 assert s.endswith('\n') and '*' not in s
 return '><msg> = *'+s[:-1]+'* ~ (+o ><msg> ~'
wrap={f.__name__:f for f in [inline21,santa,nymal,wpost,schmuu,fysh]}
labels={
'inline21':['Inline','8-bit register and memory subset / Python WASI'],
'santa':['SANTA','EarthRulerr arithmetic and line output subset / Python WASI'],
'nymal':['Nymal','Stack stack and arithmetic subset / Python WASI'],
'wpost':['W (A)','Postfix string and number subset / Python WASI'],
'schmuu':['Schmuu','Printer, variables and nested repetition subset / Python WASI'],
'fysh':['Fysh','Scales, variables, bubbles and arithmetic subset / Python WASI']}
cases={
'inline21':[(r'\0:h(6:d)\1:h(7:d)**0:h/1:h"1:h//','42'),(r'$[0:h](64:d)0:h<[0:h]+0:h*0:h//','A'),('$s[0:h](Hello, World!:a)*s[0:h]//','Hello, World!'),(inline21('a"b'),'a"b')],
'santa':[('CHRISTMAS! COOKIES 6 MILK 7 MULTIPLY ADD','42\n13\n'),('CHRISTMAS! COOKIES 21 MILK 4 DIV SUB','5\n17\n'),(santa(' msg\n'),' msg\n')],
'nymal':[('#10 :]#"6"#"7"x(/','42'),('#10 :]#"65"^)#"1"+)/','AB'),('#10 :]"one""two"[(/','onetwo'),(nymal('Hi"\n'),'Hi"\n')],
'wpost':[('6 7*','42'),('pqS+"pqS+','pqS+"pqS+'),('65C66C+','AB'),(wpost('a"b'),'a"b')],
'schmuu':[(paper('Repeat this atleast 3 times.\nDo the thing where you write on the Paper with "ha".\nAnd that\'s about it.'),'hahaha'),(paper("Don't forget that item has the Count of 42 in it.\nDo the thing where you write on the Paper with ITEM."),'42'),(schmuu('a"b\nc'),'a"b\nc')],
'fysh':[('><steven> = ><{{(°> <3 ><{{{°> ~ (+o ><steven> ~','42\n'),('><x> = ><{{{°> <°)})>< ~ >><x> ~ (+o ><x> ~','6\n'),(fysh('hello ~\n'),'hello ~\n')]}
negative=dict(inline21='+0:h',santa='CHRISTMAS! MULTIPLY',nymal='#10 :]+/',wpost='1+',schmuu=paper('Do the thing where you write on the Paper with missing.'),fysh='(+o ><missing> ~')
revs=dict(inline21=98582,santa=105440,nymal=158068,wpost=191884,schmuu=121755,fysh=202443)
def register(reg):
 for n in wrap:reg(n,'python',['-B','/tools/spire48621a/run.py',n],cases[n],'esolangs.org/w/index.php?oldid='+str(revs[n]))
