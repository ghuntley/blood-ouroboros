import json,re
def eyes(s):
 assert '"' not in s and '\\' not in s
 return '👀/"'+s+'"\\\n'
def raymond(s):return '⎕ ← '+json.dumps(s,ensure_ascii=False)+'\n'
def group(s):
 assert s.endswith('\n')
 source=json.dumps(s[:-1])[1:-1].replace('\\"',r'\u0022').replace("'",r'\u0027')
 return "@me: x is '"+source+"'\n@prof: here's our answer: x\n"
def abstract(s):
 assert s.isascii()
 return "a&!'"+re.sub(r"""['"\\\r\n]""",lambda m:"' "+str(ord(m[0]))+" '",s)+"'0 a@.\n"
def sux(s):
 assert '"' not in s
 return '["'+s+'".]\n'
wrap={'sux42':sux,'grouppr42':group,'raymond42':raymond,'eyes42':eyes,'abstract42':abstract}
labels={k:[label,desc+' / CPython WASI'] for k,label,desc in zip(wrap,['Suxesol','Group Project','Raymond','👀','Abstract'],['Finite Suxesol with string variant and loops','Group transcript variables, deadlines and expressions','Raymond scalar expression and port subset','Eyes nested expression and variable evaluator','Abstract stack pointers, identifiers and numeric expressions'])}
refs=dict(zip(wrap,['esolangs.org/wiki/Suxesol','esolangs.org/wiki/Group_Project','esolangs.org/wiki/Raymond','esolangs.org/wiki/%F0%9F%91%80','esolangs.org/wiki/Abstract']))
controls={
 'sux42':[('[3["ha".]]','hahaha'),('[5 1!1@+. ]','6'),('[+][7 0*.]','8')],
 'grouppr42':[("@me: x is 6 * 7\n@prof: here's our answer: x","42\n"),("@me: x is 2\n@deadline: due in 3\n@slacker: when is it due\n@me: x is x + 5\n@deadline: done\n@slacker: I'll send it later\n@prof: here's our answer: x","17\n"),(group('a "t"\\\n'), 'a "t"\\\n')],
 'raymond42':[("x@② ← 21\n⎕ ← x × 2",'42'),('⎕ ← "hi" × 2','hihi'),('⎕ ← 22 - 1','21')],
 'eyes42':[('👀/✖/6\\/7\\\\','42'),('📩/"a"\\/9\\👀/📨/"a"\\\\','9'),('👀/➖/9\\/3\\\\','6')],
 'abstract42':[('a 6 7 * ! a @ :','42'),('8 2 + 3 * :','30'),(abstract('code\n'),'code\n')]
}
negative=dict(zip(wrap,['[+]','@me: print 1','⎕ ← z','👀/📨/"b"\\\\','999999999@']))
def register(reg):
 for k in wrap:reg(k,'python',['-B','/tools/spire48642a.py',k],controls[k],refs[k])
