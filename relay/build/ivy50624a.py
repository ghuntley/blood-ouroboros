from json import dumps as q
def lime(s):
 assert s.endswith('\n') and all(line.count('(')==line.count(')') for line in s.splitlines())
 return ''.join("Printed ("+line+") Possum\n" for line in s.splitlines())+'and\n'
def cupl(s):
 assert "'" not in s and s.endswith('\n')
 return ''.join(" WRITE '"+line+"'\n" for line in s.splitlines())+' STOP\n'
def janus(s):
 assert s.endswith('\n')
 return 'procedure main()\n print('+q(s[:-1])+')\n'
def dfpp(s):return q(s)+'~j;mjS\n'
def clfce(s):return 'compile [1]\ntherm('+q(s)+')\n'
def simpbody(s):
 return 'syntax_nat natCons\nsyntax_list nil cons\nsyntax_char char\nsyntax_str str\n'+s+'\n'
def simp(s):return simpbody('main(x) === takeFirst('+q(s)+', x)\ntakeFirst(a, b) === a')
wrap=dict(imlime=lime,cupl24=cupl,janus24=janus,dfpp24=dfpp,clfce=clfce,simp24=simp)
labels={
 'imlime':["I'm lime","Named cells, multilingual numerals and jumps / CPython WASI"],
 'cupl24':['CUPL','Cornell scalar LET and field WRITE subset / CPython WASI'],
 'janus24':['Janus (time-reversible computing programming language)','Reversible scalar procedure interpreter / CPython WASI'],
 'dfpp24':['Deadfish++','Signed tape, string variables and counted-down loops / CPython WASI'],
 'clfce':['CLFCE','Compile ranges, expressions, variables and conditionals / CPython WASI'],
 'simp24':['Simp','Innermost term rewriting subset / CPython WASI']}
base='esolangs.org/w/index.php?title='
refs=dict(imlime=base+'I%27m_lime&oldid=151567',cupl24='gitlab.com/esr/cupl/-/tree/9cc5eb337bf3eda69420890ffcbd1b7cf5679eda',janus24='github.com/kirkedal/Jana-JanusInterp/tree/23ee835639e292de740e035f044b3779aeced3dc',dfpp24=base+'Deadfish%2B%2B&oldid=127740',clfce=base+'CLFCE&oldid=148163',simp24=base+'Simp&oldid=198536')
def jp(s):return 'procedure main()\n'+s+'\n'
tests={
 'imlime':[('Loudness (Test) Unforeseeable (Test) February (Zero) Nourishment (I) Let\'s (Uno)\nNope Printed (ok) and\nYeah Printed (bad) and','ok'),('Hoot (Three)\nPrinted (bad) and\nProbably (II) Possum and','2\n'),(lime('good (day)\n'),'good (day)\n')],
 'cupl24':[(' LET A = 6\n LET B = A*7\n WRITE /B\n STOP\n','42.000000000\n'),(" LET X = 11-2*3\n WRITE 'x=',/X\n STOP\n",'x=5.000000000\n'),(cupl('A\nB\n'),'A\nB\n')],
 'janus24':[(jp('int x\nx += 6*7\nprintf("%d",x)'),'42\n'),('procedure step(int a)\na += 7\na -= 3\n'+jp('int x\nx += 2\ncall step(x)\nprintf("%d",x)\nuncall step(x)\nprintf("%d",x)'),'6\n2\n'),(janus('hi\n'),'hi\n')],
 'dfpp24':[('iiisdo','8'),('iii(od)','321'),('65~j;mjcriisoc','A4\x04'),(dfpp('line\n"hi"'),'line\n"hi"')],
 'clfce':[('compile [1-3]\na(7)\na(a*6)\ntherm(a)','42'),('compile [1-3]\nx(3)\nif(x=3) then(therm("yes"))\nelse(therm("no"))','yes'),(clfce('line\n'),'line\n')],
 'simp24':[(simpbody('main(x) === fst(swap(pair("A","B")))\nswap(pair(x,y)) === pair(y,x)\nfst(pair(x,y)) === x'),'B'),(simpbody('main(x) === dec(succ(zero))\ndec(succ(x)) === x\nzero === "0"'),'0'),(simp('one\ntwo'),'one\ntwo')]}
bad=dict(imlime='Probably (Two) Probably (Three) and',cupl24=' WRITE /X\n STOP\n',janus24=jp('int x\nx += x'),dfpp24='"text"~j;mjo',clfce='compile [1]\ntherm(z)',simp24=simpbody('main(x) === y'))
def register(reg):
 for k,v in tests.items():reg(k,'python',['-B','/tools/ivy50624a.py',k],v,refs[k])
