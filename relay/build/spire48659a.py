from json import dumps
def bang(s):
 assert s.endswith('\n') and '/n'!=s[:-1] and '\n' not in s[:-1]
 return '!-\n#_'+s[:-1]+'\n#_/n\n-!\n'
def cal(s):
 return "BEGIN MESSAGE('%1', '"+s.replace("'","''")+"'); END.\n"
def alm(s):
 return 'main > { print > {'+dumps(s)+'} }'
def shade(s):
 return 'Pr '+dumps(s)
def kaos(s):
 assert s.endswith('\n')
 return 'print '+dumps(s[:-1])+'\n'
def fermat(s):
 assert s.endswith('\n') and "'" not in s
 return "!!('"+s[:-1]+"');\n"
wrap={'bang59':bang,'cal59':cal,'almfc59':alm,'shade59':shade,'kaos59':kaos,'fermat59':fermat}
labels={
 'bang59':['!','PersonMan typed variable, boolean and addition interpreter / CPython WASI'],
 'cal59':['C/AL','C/SIDE block, assignment, conditionals and MESSAGE subset / CPython WASI'],
 'almfc59':['ALMFCPLIR','Command expressions, shared bindings and main subset / CPython WASI'],
 'shade59':['▓','Cotikthetik arithmetic, conversion, If and Rep subset / CPython WASI'],
 'kaos59':['chaos-lang','Chaos numeric and string statement subset / CPython WASI'],
 'fermat59':['Fermat','Robert Lewis Fermat integer expressions and output subset / CPython WASI']}
refs=['esolangs.org/w/index.php?title=!&oldid=130000','en.wikipedia.org/wiki/C/AL','esolangs.org/w/index.php?title=ALMFCPLIR&oldid=166278','esolangs.org/w/index.php?title=%E2%96%93&oldid=159771','github.com/chaos-lang/chaos','rosettacode.org/wiki/Arithmetic/Integer#Fermat']
tests={
'bang59':[('!-\n$a ? 4\n$b ? 9\n#$ $a + $b\n-!','13'),('!-\n!ok ? !!\n#!ok\n#_/n\n!ok ? !\n#!ok\n-!','1\n0'),('!-\n_hi ? Hello\n_there ? World\n#_ _hi + _  + _there\n-!','Hello World')],
'cal59':[("BEGIN N := 6 * 7; MESSAGE('n=%1', N); END.",'n=42'),("BEGIN X := 8; IF X > 7 THEN MESSAGE('yes'); END.",'yes'),("BEGIN MESSAGE(STRSUBSTNO('%2 %1','A','B')); END.",'B A')],
'almfc59':[('main > { {a,b} > {"yes"} print > {b} print > {a} }','yesyes'),('main > { {n} > {32} print > {n} }','32'),('main > { {x} > {"a"} {y} > {x} print > {y} }','a')],
'shade59':[('Let a = 4\nRep[3] {a += 2}\nPr a','10'),('Let a = "7"\nYpt a\nIf a > 3 {Pr a@5}','12'),('Let a = 5\nPr a&1','4')],
'kaos59':[('num x = 8\nnum y = 5\nprint x * y + 2','42\n'),('num a = 7\nprint a - 3\nprint a','4\n7\n'),('str s = "abc"\nprint s','abc\n')],
'fermat59':[('x := 4; !!(x^3);','64\n'),('a := 9; b := 4; !!(a|b); !!(a\\b);','1\n2\n'),("!!('v=',2+4*5);",'v= 22\n')]}
bad=['!-\n$x ? bad\n-!',"BEGIN MESSAGE('%1',x); END.",'main > { print > {unknown} }','Ypt q','num v = "a"','!!(3\\0);']
def register(reg):
 for k,ref in zip(wrap,refs):reg(k,'python',['-B','/tools/spire48659a/run.py',k],tests[k],ref)
