import json,re
def line(s):
 assert s.endswith('\n') and s.isascii()
 return json.dumps(s[:-1])
def arbre(s):return 'main():\n  '+json.dumps(s)+' -> io\n'
def rhope(s):return 'Main(0,0)\n|:\n    Print['+line(s)+']\n:|\n'
def gsql(s):return 'CREATE QUERY emit() FOR GRAPH G { STRING msg = '+line(s)+'; PRINT msg; }\n'
def mini(s):
 return ''.join('?c '+str(ord(x))+'\n' if x in ('"', '\n') else '?"'+x+'"\n' for x in re.findall(r'["\n]|[^"\n]+',s))
class TV(str):pass
def encode(s):return s.translate({i:'$'+chr(i)+':' for i in range(128)})
def two(s):
 assert s.isascii()
 d='__INSERT_TABLE__'
 r=TV(d.join(encode(x) for x in s.split(d))+'\n')
 r.original=s
 return r
def tbl(s):
 if not isinstance(s,TV):return 'dump '+line(s)+';\n'
 return 'defvar s = '+json.dumps(s.original)+';\ndump "$" # !interleave(!foreach(i,!range(!size(s)),!substr(s,i,1)),":$") # ":";\n'
wrap=dict(arbre02=arbre,rhope02=rhope,gsql02=gsql,mini02=mini,tblgen02=tbl,twovar02=two)
labels={
'arbre02':['Arbre','Arithmetic, case conversion, range iteration and io / QuickJS'],
'rhope02':['Rhope','Alpha 1 serial scheduling of Main, nested If and Print / QuickJS'],
'gsql02':['GSQL','TigerGraph query scalar locals, arithmetic and PRINT values / QuickJS'],
'mini02':['Minimialized Programming Language 2','Assignments, prefix arithmetic, strings and character output / QuickJS'],
'tblgen02':['LLVM TableGen','defvar, dump, strings, arithmetic, ranges and foreach / QuickJS'],
'twovar02':['Two variable language','Two unsigned registers, arithmetic and structured control / QuickJS']}
refs=dict(arbre02='https://rosettacode.org/wiki/Category:Arbre',rhope02='https://rosettacode.org/wiki/Category:Rhope',gsql02='https://docs.tigergraph.com/gsql-ref/current/querying/output-statements-and-file-objects',mini02='https://esolangs.org/w/index.php?title=Minimialized_Programming_Language_2&oldid=168220',tblgen02='https://llvm.org/docs/TableGen/ProgRef.html',twovar02='https://esolangs.org/w/index.php?title=Two_variable_language&oldid=142457')
def register(reg):
 tests={
 'arbre02':[("main():\n  uppercase('test') + lowercase('X') -> io","TESTx"),("main():\n  for x in [2..4]\n    x*2 -> io","468")],
 'rhope02':[(rhope('A\n').replace('Print["A"]','If[False]\n|:\nPrint["B"]\n:||:\nPrint["A"]\n:|'),'A\n'),(rhope('X\n').replace('Print["X"]','If[True]\n|:\nPrint[42]\n:||:\nPrint[5]\n:|'),'42\n')],
 'gsql02':[('CREATE QUERY test() FOR GRAPH G { INT x = 7; INT y = 6; PRINT x*y; }','42\n'),('CREATE QUERY test() FOR GRAPH G { INT a = 8; a = a+1; PRINT a; PRINT a-2; }','9\n7\n')],
 'mini02':[('=t"hello"\n?t\n?c 33','hello!'),('=x7\n?* x 6','42')],
 'tblgen02':[('defvar a = !mul(6,7); dump !add(a,1);','43\n'),('defvar s = "abcd"; dump !interleave(!foreach(k,!range(3),!substr(s,k,1)),",");','a,b,c\n'),(tbl(two('X$\n')),two('X$\n'))],
 'twovar02':[('3{.<}','321'),('7|6*.','42'),('2[3!+].(4.)','164')]}
 for k,t in tests.items():
  t.append((wrap[k]('Lamp 4\n'),'Lamp 4\n'))
  reg(k,'qjs',['--std','--script','/tools/arc49702a/guest.js',k],t,refs[k])
