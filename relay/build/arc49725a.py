def lds(s):
 s=s.encode().decode('latin1'); assert '\0' not in s
 return 'SECTIONS { .text : { ASCIZ "'+s.translate({i:'\\%03o'%i for i in range(256) if i>=127 or i in [9,10,13,34,59,92]})+'" } }'
def iam(s):
 assert '✨' not in s and '\n' not in s
 return "it's not JellyBean ✨it's a "+s+"✨"
def nq(s):
 t=s.encode().decode('latin1')
 return 'print("'+t.translate({i:'\\%03o'%i for i in range(256) if i<=32 or i>=127 or i in (34,59,92)})+'");'
def ix(s):
 assert not any(c.isspace() for c in s)
 return s[:3]+' + '+s[3:]
def smith(s):
 assert ';' not in s and '\n' not in s
 return 'MOV R0,10\nMOV R2,0\nSUB R2,1\nMOV R[R0],"'+s+'"\nMOV TTY,R[R0]\nSUB R0,R2\nMOV R1,R[R0]\nNOT R1\nNOT R1\nMUL R1,7\nCOR +1,-6,R1\n'
def amp(s):
 assert s.endswith('\n')
 return ''.join('&-print '+x+'\n' for x in s[:-1].split('\n'))
wrap={'ampdash':amp,'smith25':smith,'ldscript':lds,'inamiae':iam,'iexp25':ix,'newsqueak':nq}
labels={
 'ampdash':['&-/','Named variables and line output / Python WASI'],
 'smith25':['SMITH','Register arithmetic, indirect strings and terminal COR / C WASI'],
 'ldscript':['Linker Script','GNU ld data section and symbol expressions / Python WASI'],
 'inamiae':["It's not a mistake it's an esolang",'Named cells, arithmetic and JellyBean / Python WASI'],
 'iexp25':['Iexp','Infix string operations and dotted precedence / Python WASI'],
 'newsqueak':['Newsqueak','Scalar expressions, array operations and print / Python WASI']}
tests={
 'ampdash':[('&-variable x first\n&-variable x second\n&-printv x','second\n'),('&-hlwr\n&-halt\n&-print a','Hello World!\n'),('&-print A\n&-print B','A\nB\n')],
 'smith25':[('MOV R1,6\nMUL R1,7\nMOV TTY,R1\n','*'),('MOV R0,100\nSUB R0,35\nMOV TTY,R0\n','A'),(smith('abc'),'abc')],
 'ldscript':[('SECTIONS { .text : { t = 6; BYTE(t*7) } }','*'),('SECTIONS { .text : { SHORT(0x4241) } }','AB'),(lds('"\n'), '"\n')],
 'inamiae':[("it's not x ⭐it's a 0⭐ and ⭐it's a 6⭐ and ✨it's an overwrite✨\nit's not x ⭐it's a 0⭐ and ⭐it's a 7⭐ and ✨it's a multiplication✨\nit's not JellyBean x",'42'),("it's not JellyBean ⭐it's a yes⭐",'yes'),(iam('abc'),'abc')],
 'iexp25':[('ab + cd - bc','ad'),('a + b ·- b','a'),('* or abc','abc')],
 'newsqueak':[('c:=print(6*7);print(c);','42'),('print("abc" cat "de");','abcde'),('print(len "abc");','3')]}
bad={'ampdash':'&-printv x','smith25':'ADD R0,1','ldscript':'SECTIONS { .text : { BYTE(x) } }','inamiae':"it's not JellyBean missing",'iexp25':'foo - z','newsqueak':'print(x);'}
refs={'ampdash':'esolangs.org/w/index.php?title=%26-/&oldid=148749','smith25':'github.com/catseye/SMITH/tree/e263ad789cbc9be7f4fcaf943e72f8930cf9f40f','ldscript':'sourceware.org/binutils/docs/ld/Output-Section-Data.html','inamiae':'esolangs.org/w/index.php?title=It%27s_not_a_mistake_it%27s_an_esolang&oldid=95635','iexp25':'esolangs.org/w/index.php?title=Iexp&oldid=53795','newsqueak':'swtch.com/~rsc/thread/newsqueak.pdf'}
def register(reg):
 for n in labels:
  vm,args=('arc49725a',[]) if n=='smith25' else ('python',['-B','/tools/arc49725a/'+n+'.py'])
  reg(n,vm,args,tests[n],refs[n])
