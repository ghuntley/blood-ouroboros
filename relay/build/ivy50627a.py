import json
D='__INSERT_TABLE__'
class Source(str):pass
def generated(t,s):
 x=Source(t);x.target=s;return x
def expand(s,f):
 assert s.isascii()
 table={i:f(i) for i in range(128)}
 return D.join(p.translate(table) for p in s.split(D))
def lamb(s):return generated(expand(s,lambda i:'(%02X)O'%i)+'\n',s)
def sov(s):
 assert s.endswith('\n') and not any(x in s[:-1] for x in ' {}\n')
 return generated("'"+s[:-1]+" print\n",s)
def pano(s):
 t=s.target.target
 text='"'+''.join(('"+chr$('+str(ord(c))+')+"' if c in '\n"\\' else c) for c in t)+'"'
 return 'dim s$,i%\ns$='+text+'\nprint "\'";\nfor i%=1 to len(s$)\nprint "("+right$("0"+hex$(asc(mid$(s$,i%,1))),2)+")O";\nnext i%\nprint " print"\n'
def omi(s):return generated(expand(s,lambda i:str(i)+' printc '),s)
chars='0123456789 printc'
dbmap={ord(c):chr(65+i)+'>' for i,c in enumerate(chars)}
def dbinit(x,v):
 return x+'<'+str(v%9)+('*'+x+'9')*(v//9)
def db(s):
 pre=''.join(dbinit(chr(65+i),ord(c)) for i,c in enumerate(chars))
 return generated(pre+D.join(part.translate(dbmap) for part in s.split(D))+'$0',s)
def py(s):
 pre=s[:s.index('>')-1]
 return 'print("'+pre+'",end="");\nfor c in '+json.dumps(s.target.target).replace('$',r'\u0024')+' {\nfor b in str(ord(c))+" printc " {\nprint(chr("'+chars+'".index(b)+65)+">",end="");\n}\n}\nprint(chr(36)+"0",end="");\n'
wrap={'pyb27':py,'dbfv27':db,'omic27':omi,'pano27':pano,'sov27':sov,'lam27':lamb}
def table(d,k):
 if k in ['sov27','lam27']:return lamb(d)[:-1]
 if k=='dbfv27':return omi(d).translate(dbmap)
 if k=='omic27':return omi(d)
 return d
labels={k:[n,d+' / CPython WASI'] for k,n,d in [
 ('pyb27','PythBrSc','Brace-delimited nested iteration, character conversion and expressions'),
 ('dbfv27','DBFV!','Wrapping byte register instructions with stack and output'),
 ('omic27','Omicron','Sparse memory, pointers, indirect references and integer arithmetic'),
 ('pano27','Panoramic','BASIC-style DIM, FOR loops and string expressions'),
 ('sov27','Soviet Script','Local word definitions, quotation and stack output'),
 ('lam27','Lambdastack','Byte stack, bit truth tables, variables and selection')]}
refs={'sov27':'github.com/Baidicoot/soviet-forth/tree/94df39976368be77e0b19f08585664585f104c80','pano27':'rosettacode.org/wiki/Loops/For?oldid=423504#Panoramic'}
for k,pin in [('pyb27',158700),('dbfv27',96949),('omic27',197892),('lam27',53722)]:refs[k]='esolangs.org/w/index.php?oldid='+str(pin)
tests={
'pyb27':[('for c in "az" {\nprint(chr(ord(c)+1));\n}','b\n{\n'),('print(7*6);','42\n'),('for a in "12" {\nfor b in "pq" {\nprint(b+a,end="");\n}\n}','p1q1p2q2')],
'dbfv27':[('A<7*AA*AA*AA*A9A>','A'),('X<0X-X+X>X+X>','\0\1'),('A<8*AA*AA*AAA/ /BB+B>','A')],
'omic27':[('41 ++ print','42'),('7 > 6 * @0 print','42'),('65 printc < 66 printc > ++ ++ printc','ABC')],
'pano27':[('dim x,y\nfor x=1 to 3\nfor y=1 to x\nprint "*";\nnext y\nprint\nnext x','*\n**\n***\n'),('dim x%\nx%=6*7\nprint x%','42\n'),('dim s$,i%\ns$="ab"\nfor i%=1 to len(s$)\nprint hex$(asc(mid$(s$,i%,1)));\nnext i%','6162')],
'sov27':[("'A 'B print print","B\nA\n"),("'hi : ''yes 'print ;\nhi hi","yes\nyes\n"),("'pair : {print print} ;\n{north south} pair","south\nnorth\n")],
'lam27':[("(41)(20)6'O","a"),("(42)"+chr(96)+"ggO","B"),("1(41)(42)?O","B")]}
bad={'pyb27':'for i in "a" {','dbfv27':'/A','omic27':'@9 print','pano27':'print missing','sov27':'print','lam27':'O'}
def register(reg):
 for k in labels:reg(k,'python',['-B','/tools/ivy50627a/main.py',k],tests[k],refs[k])
