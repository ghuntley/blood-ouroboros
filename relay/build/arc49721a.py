# SPDX-License-Identifier: 0BSD
import re,json
def pal(body):
 return 'method run(var eventInfo Event)\n'+body+'\nendmethod\n'
def objectpal(s):
 return pal('message('+'+'.join('chr('+str(ord(x))+')' if x in ('"','\n','\r') else '"'+x+'"' for x in re.split('(["\n\r])',s) if x)+')')
def mkhedruli(s):
 assert s.endswith('\n')
 return 'print('+json.dumps(s[:-1])+');\n'
def inspace(s):
 assert '\n' not in s and ')' not in s and '(' not in s
 return 'comet (text) ('+s+')\nearth (text)\nbigfreeze\n'
def tier21(s):
 assert not set('"\n\\').intersection(s)
 return '"'+s+'"{#'
def num256(s):
 assert ';' not in s
 return '5q'+s+';q;'
unsafe='%"\\;()&/\t\r\n'
tables={ord(x):'%%%02X'%ord(x) for x in unsafe}
def faf21(s):
 assert s.isascii()
 return '1SetValueStr/'+s.translate(tables)+'&2Print&3End'
wrap={f.__name__:f for f in (objectpal,mkhedruli,inspace,tier21,num256,faf21)}
cases={
'objectpal':[(pal('var\ni SmallInt\nendvar\ni=6*7\nmessage(i)'),'42'),(pal('message("A"+chr(66))'),'AB'),(objectpal('abc"\n'),'abc"\n')],
'mkhedruli':[('let nums ← [1,2,3];\nprint(Σ (nums * 7));','42\n'),('print(√ 81);','9\n'),('print(√ 2);','1.4142135623730951\n'),(mkhedruli('Hi"\n'),'Hi"\n')],
'inspace':[('asteroid (v) (41)\nblackhole v+1\nearth (v)','42'),('pluto (\\65)\npluto (\\66)\nbigfreeze','AB'),(inspace('x32'),'x32')],
'tier21':[("'6'['7'*{#",'42'),("'0'!{#",'1'),(tier21('Hi!'),'Hi!')],
'num256':[('5z3;6;^z>0^z;z--;61;^62;6','321'),('5x8;x++;x;','9'),(num256('abc23'),'abc23')],
'faf21':[('1SetValueNum/6&2Push&3SetValueNum/7&4Push&5Multiply&6Print','42'),('3PrintAscii&1SetValueNum/65&2If/1PrintAscii','AA'),(faf21('a;%/&"b'),'a;%/&"b')]}
negative=dict(objectpal=pal('message(q)'),mkhedruli='print(x);',inspace='earth (x)',tier21="'0'['5'/{#",num256='61;',faf21='1Multiply')
labels={k:[name,desc+' subset / CPython WASI'] for k,(name,desc) in zip(wrap,[('ObjectPAL','Paradox run method, arithmetic and message sink'),('Mkhedruli','Array broadcasting, folds and scalar expressions'),('InSpace','Typed data and conditional loop interpreter'),('Tier','One-row stack and temporary register interpreter'),('256','Declarations, counting loops and branches'),('FilesAndFolders!','In-memory folder stack and conditional evaluator')])}
refs=['www.nknabe.dk/database/documents/Paradox7-for-Windows.pdf','191868','183882','100844','196804','145242']
def register(reg):
 for k,r in zip(wrap,refs):
  reg(k,'python',['-B','/tools/arc49721a/run.py',k],cases[k],r if not r.isdigit() else 'esolangs.org/w/index.php?oldid='+r)
