import json
D='__INSERT_TABLE__'
class Layer(str):pass
def table(d,k):
 if k=='dual45':return d.translate({i:f'r {i}\nc\n' for i in range(128)})
 if k=='numsym45':return d.translate({i:fmt(i) for i in range(128)})
 return d
def expanded(s,k,head='',tail=''):
 assert s.isascii()
 p=Layer(head+D.join(table(x,k) for x in s.split(D))+tail)
 p.raw=s
 return p
def dual(s):return expanded(s,'dual45','@ .\n','h\n')
def fmt(i):return f'{i//100}55+*{i//10%10}+55+*{i%10}+$'
def num(s):return expanded(s,'numsym45')
def quote(s):return json.dumps(s,ensure_ascii=True)
def kprog(body):return 'class Main {\noperation run() : Void is do\n'+body+'\nend\n}\n'
def kermeta(s):
 assert s.endswith('\n')
 return kprog('stdio.writeln('+quote(s[:-1])+')')
def orwell(t):
 s=t.raw
 chars=sorted(set(s+'0123456789abcdefX'))
 rules=[]
 for c in chars:
    q=quote(c)[1:-1].replace("'",r"\'")
    rules.append("emit '"+q+"' = "+quote(table(c,'dual45')))
 return '\n'.join(rules)+'\nwalk [] = "h\\n"\nwalk (x:xs) = emit x ++ walk xs\n"@ .\\n" ++ walk '+quote(s)+'\n'
def jal(t):
 data=t.raw
 rows=''.join(fmt(i) for i in range(128))
 width=str(len(fmt(0)))
 return ('include serial_hardware\nconst byte program[] = '+quote(data)+'\nconst byte rows[] = '+quote(rows)+
 '\nvar dword i\nvar dword j\nfor count(program) using i loop\nfor '+width+' using j loop\nserial_hw_write(rows[program[i] * '+width+' + j])\nend loop\nend loop\n')
def alfie(s):return 'A='+quote(s)+', B=A, C=Output'
def foo(s):return 'begin\nprints('+quote(s)+')\nend\n'
wrap=dict(foogol45=foo,alfie45=alfie,jal45=jal,numsym45=num,orwell45=orwell,dual45=dual,kermeta45=kermeta)
def jp(body):return 'include serial_hardware\n'+body+'\n'
def fp(body):return 'begin\n'+body+'\nend\n'
def dp(body):return '@ .\n'+body+'\nh\n'
info={
'foogol45':('foogol','Integer declarations, assignment, blocks, conditionals and loops','www.bertnase.de/html/foogol.html',fp('printn(missing)'),[
 (fp('integer n;\nn := 7*6;\nprintn(n)'),'42'),
 (fp('integer n;\nn := 3;\nwhile n # 0 do begin\nprintn(n);\nn := n-1\nend'),'321'),
 (fp('integer x;\nx := 2;\nif x = 2 then prints("ok");\nprint'),'ok\n')]),
'alfie45':('Alfie','Alfie-2 presumed output from binding chain and integer expressions','esolangs.org/w/index.php?oldid=98204','A=Output',[
 ('A=6, B=7, C=A*B, D=Output','42'),
 ('A=1, B=A+1, C=Output','2'),
 ('A=8, B=A-3, C=A*B, D=C, E=Output','40')]),
'jal45':('JAL','PIC byte arrays, counted loops and Jallib serial output','github.com/jallib/jallib/tree/bd0e31182b92006644393858db1a59593841ab2d',jp('serial_hw_write(z)'),[
 (jp('var byte a = 250\na = a + 71\nserial_hw_write(a)'),'A'),
 (jp('var byte i\nfor 3 using i loop\nserial_hw_write(i+65)\nend loop'),'ABC'),
 (jp('const byte t[] = "ab"\nserial_hw_write(t[1])\nserial_hw_write(t[0])'),'ba'),
 (jal(num('A')),fmt(65))]),
'numsym45':('NumSym','Stack reversal, arithmetic, comparisons and loops','esolangs.org/w/index.php?oldid=174143','2+',[
 ('67*#','42'),('123@###','123'),('3[!#1-];','321'),('62>3!=##','11')]),
'orwell45':('Orwell','Character pattern equations and structural recursion on strings','homepages.inf.ed.ac.uk/wadler/papers/orwell/orwell1.pdf',"f 'x'",[
 ('"ha" ++ "!"','ha!'),
 ("f 'A' = \"red\"\nf 'B' = \"blue\"\nf 'B'",'blue'),
 ("a '1' = \"x\"\na '0' = \"\"\nf [] = \"!\"\nf (h:t) = a h ++ f t\nf \"1011\"",'xxx!')]),
'dual45':('Dual tape ez','Labeled instruction and operand memory, two registers and jumps','esolangs.org/w/index.php?oldid=89211','@ j @missing\n',[
 (dp('r 12\nr 5\ns\nn'),'7'),(dp('r 60\nr 5\na\nc'),'A'),
 (dp('r 0\nr @ok\nz\nr 0\nn\n@ok r 42\nn'),'42'),(dp('r 73\nr @x\ne\n@x r 0\nc'),'I')]),
'kermeta45':('Kermeta','Typed operation variables, assignments, from-until loops and standard I/O','slidetodoc.com/breathe-life-into-your-metamodels-weaving-behavior-into/',kprog('stdio.writeln(oops)'),[
 (kprog('var x : Integer init 7\nstdio.writeln(x*6)'),'42\n'),
 (kprog('var y : String init "a"\ny := y + "b"\nstdio.writeln(y)'),'ab\n'),
 (kprog('from\nvar i : Integer init 0\nuntil i == 3 loop\nstdio.writeln(i)\ni := i + 1\nend'),'0\n1\n2\n')])}
compiled=('dual45','numsym45')
labels={k:[v[0],v[1]+' subset / '+('WASI SDK 35' if k in compiled else 'CPython WASI')] for k,v in info.items()}
bad={k:v[3] for k,v in info.items()}
refs={k:v[2] for k,v in info.items()}
def register(reg):
 for k,v in info.items():
    reg(k,'spr52045a' if k in compiled else 'python',[k] if k in compiled else ['-B','/tools/spr52045a/main.py',k],v[4],v[2])
