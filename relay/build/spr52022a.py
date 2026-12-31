import json
D='__INSERT_TABLE__'
class Frame(str):pass
def kap22(s):
 assert s.isascii()
 return 'io:print '+json.dumps(s)
def tbil22(s):
 assert '@' not in s and '\n' not in s
 return ' PC @'+s.replace('^','@\n PC @^')+'@\n WS'
def literal(t):
 if '\n' in t:return 'i;10@'.join(literal(x) for x in t.split('\n'))
 chunks=t.split('"')
 return 'i;34@'.join('s"'+z+'":'+str(len(z)-1)+'@' if z else '' for z in chunks)
def theory22(s):
 a,b=s.split(D)
 z=Frame(literal(a)+'s"'+D+'@'+literal(b))
 z.left,z.right=z.split(D)
 return z
def brl22(s):
 def txt(t):return t.replace('[','[[')
 return '[(define d "'+D+'")]'+txt(s.left)+'[d]":[(- (string-length d) 1)]'+txt(s.right)
def table(d):return d+'":'+str(len(d)-1)
wrap={f.__name__:f for f in (brl22,theory22,tbil22,kap22)}
labels={'brl22':['beautiful-report-language','Embedded Scheme templates / CPython WASI'],'theory22':['Theoretica','Lazily bounded number and repeating byte sequences / CPython WASI'],'tbil22':['TBIL','Pittman intermediate language assembler execution / CPython WASI'],'kap22':['KAP','Kap array expressions and io:print / CPython WASI']}
tests={
 'brl22':[('[(define n 6)(* n 7)]','42'),('[(define a "Blue")]Hello [a]','Hello Blue'),('[[[(+ 2 (string-length "aa"))]]','[4]')],
 'theory22':[('^2:3_','1 4 9 16'),('i;65@','A'),('s"ab":4@','ababa')],
 'tbil22':[(' LN 6\n LN 7\n MP\n PN\n WS','42'),(' LN 8\n DS\n AD\n PN\n WS','16'),(' PC !Hello!\n LN 7\n NE\n PN\n NL\n WS','Hello-7\r\n')],
 'kap22':[('io:print 6×7','42'),('io:print 9-2+3','4'),('io:print ⌽"xyz"','zyx')]}
bad={'brl22':'[oops]','theory22':'s"abc"@','tbil22':' AD\n WS','kap22':'io:print 1+'}
refs={'brl22':'brl.sourceforge.net','theory22':'esolangs.org/wiki/Theoretica','tbil22':'www.ittybittycomputers.com/ittybitty/tinybasic/TBEK.txt','kap22':'kapdemo.dhsdevelopments.com/reference.html'}
def register(reg):
 for k in wrap:reg(k,'python',['-B','/tools/spr52022a/'+k+'.py'],tests[k],refs[k])
