D='__INSERT_TABLE__'
digits='0123456789abcdefX'
def yy(s):
 assert not set(s.replace(D,''))&set('Y&;/#$L')
 return s+'&'
def wdata(s):
 return s.translate({i:', '+str(i)+' ' for i in range(128)})
def warsaw(s):
 assert s.isascii()
 p=Program(D.join(wdata(x) for x in s.split(D))+'\n')
 p.src=s
 return p
class Program(str):pass
def ql(p):
 import json
 x=p.src
 # Move operand punctuation and digits out of the opcode alphabet before substitutions.
 chars=set(x.replace(D,'')+digits)
 free=iter(chr(i) for i in list(range(65,127))+list(range(1,32)) if chr(i) not in chars)
 repl={}
 for c in sorted(chars.intersection(', 0123456789')):repl[c]=next(free)
 def change(a,b):return '.replaceAll('+json.dumps(a)+', '+json.dumps(b)+')'
 token='Qz19Q'
 assert token not in x
 run=chr(92)*8
 query='select '+json.dumps(x.replace(run,token))+change(token,run)+''.join(change(k,v) for k,v in repl.items())
 return query+''.join(change(repl.get(k,k),wdata(k)) for k in sorted(chars))+'\n'
wrap={'yy44':yy,'warsaw44':warsaw}
previous={'dotql19':ql}
def table(d,n):return wdata(d)
def pgql(s):
 assert s.endswith('\n') and '\n' not in s[:-1] and '\\' not in s
 return "select '"+s[:-1].replace("'","''")+"' FROM MATCH (v)\n"
wrap['pgql44']=pgql
labels={'pgql44':['pgql','PGQL single vertex matching and projection / Python WASI'],'yy44':['Y/Y','Stack and program register interpreter / Python WASI']}
controls={'yy44':[('abc#YZ&','abZ'),('abc&de&','abcabcde'),('7/&','0b111'),('x#Y&&','&')],
'pgql44':[('SELECT COUNT(n) * 42 FROM MATCH (n)','42\n'),("SELECT LOWER('RED') || UPPER('map') FROM MATCH (n)","redMAP\n"),("SELECT 'hello' FROM MATCH (n) WHERE 0 = 1",""),("SELECT 3 + 4 * 2 FROM MATCH (t)","11\n")]}
negative={'yy44':'Yx','pgql44':'SELECT missing FROM MATCH (n)'}
refs={'yy44':'esolangs.org/w/index.php?title=Y/Y&oldid=169744','pgql44':'pgql-lang.org/spec/1.5/'}
def register(reg):
 for k,(n,_) in labels.items():reg(k,'python',['-B','/tools/ivy50644a/main.py',k],controls[k],refs[k])
labels['warsaw44']=['Warsaw','Polish notation assignments, branching, loops, arithmetic and I/O / Python WASI']
refs['warsaw44']='esolangs.org/w/index.php?title=Warsaw&oldid=206392'
controls['warsaw44']=[('. * 6 7','42\n'),(': A 3 w A ; . A : A - A 1','3\n2\n1\n'),(', ? < 7 8 65 66','A'),(', 66 , 67 , 68','BCD')]
negative['warsaw44']=': 3 5'
controls['pgql44']+=[('SELECT COUNT(*) FROM MATCH (n) WHERE n.index = 2','0\n'),('SELECT 6 * n.index FROM MATCH (n)','6\n')]
