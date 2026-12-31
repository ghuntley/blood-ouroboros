import json
def literal(s):
 assert s.endswith('\n') and s.isascii()
 return json.dumps(s[:-1])
def dead(s):return 'yurikago kara\nwhen i\'m alone, i can still recall '+literal(s).replace(')',chr(92)+'u0029')+'\nhakaba made\n'
def ai(s):return 'SET msg '+literal(s)+'\nPRINT msg\n'
def si(s):return 'print '+literal(s)+'\n'
def woma(s):return 'print('+literal(s)+')\n'
def calc(s):
 assert s.endswith('\n') and not any(c in s for c in '()')
 return ''.join('(puts '+v+')\n' for v in s[:-1].split('\n'))
def free(s):
 assert ']' not in s
 return 'O['+s+']\n'
wrap=dict(deadgf=dead,aigenlang=ai,si02=si,woma=woma,calcscript=calc,freeeso=free)
labels={
 'deadgf':['Deadgirlfriend','Variables, output and indented conditionals / QuickJS'],
 'aigenlang':['AIGenLang','Prefix arithmetic, assignment, IF and LOOP / QuickJS'],
 'si02':['思','Register machine and kernel arithmetic / QuickJS'],
 'woma':['Woma','Function definitions, typed bindings and returns / QuickJS'],
 'calcscript':['Calcscript','Numeric recursive functions and line output / QuickJS'],
 'freeeso':['Free Esolang','Comment literals, stack and arithmetic / QuickJS']}
def register(reg):
 refs={'deadgf':'esolangs.org/wiki/Deadgirlfriend','aigenlang':'esolangs.org/wiki/AIGenLang',
 'si02':'esolangs.org/wiki/%E6%80%9D','woma':'pypi.org/project/Aspidites/0.18.11/',
 'calcscript':'rosettacode.org/wiki/Category:Calcscript','freeeso':'esolangs.org/wiki/Free_Esolang'}
 tests={
 'deadgf':[("yurikago kara\nwhile gazing upon the setting sky, 8ing far away\nbut still, if sky anyone could 8:\n   when i'm alone, i can still recall sky\nhakaba made","8\n"),("yurikago kara\nbut still, if 2 anyone could 3:\n  when i'm alone, i can still recall 0\nwhen i'm alone, i can still recall 4\nhakaba made","4\n")],
 'aigenlang':[('SET a 5\nSET r 1\nLOOP\nIF a == 0\nPRINT r\nENDLOOP\nENDIF\nSET r MUL r a\nSET a SUB a 1\nENDLOOP','120\n'),('SET x ADD 4 6\nIF x < 9\nPRINT 1\nELSE\nPRINT x\nENDIF','10\n')],
 'si02':[('7=> x\n6*> x\nx-> ker\nprint ker\nprint x','42\n0\n'),('8=> a\n3=> b\na (=) b\n1-> a\nprint a','2\n')],
 'woma':[('(Add(x = 0 -> number; y = 0 -> number)) number\n    <*> x + y\nprint(Add(10, 2))','12\n'),('n = 6 * 7 -> int\nn<?>print(n)','42\n')],
 'calcscript':[('(fn fac (n) (eq (any= n 1) 1 (* n (fac (- n 1)))))\n(p (fac 5))','120\n'),('(let v 7) (p (+ 2 (* 3 v)))','23\n')],
 'freeeso':[('~~加q','1'),('~5:q3q','291'),("O[go]~5q","go29")]}
 for k,t in tests.items():
  t.append((wrap[k]('Lamp 4\n'),'Lamp 4\n'))
  reg(k,'qjs',['--std','--script','/tools/spire48602a/guest.js',k],t,refs[k])
