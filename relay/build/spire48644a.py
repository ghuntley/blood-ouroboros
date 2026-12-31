def rsr(s):
 assert s.endswith('\n') and not any(c in s[:-1] for c in '"\n')
 return 'arata "'+s[:-1]+'" '
def stack(s):
 assert s.endswith(' ') and ' '.join(s.split())+' '==s and ':' not in s.split()
 return ': '+s+':\n'
def cl(s):
 assert s.endswith('\n') and '&' not in s and '\n' not in s[:-1]
 return 'WRITE '+s
def prog(s):
 assert s.isascii()
 return '%import textio\nmain {\nsub start() {\ntxt.print(iso:"'+s.replace('\\','\\\\').replace('"','\\"').replace('\n','\\x0a')+'")\n}\n}\n'
wrap={'rsrpl44':rsr,'sstak44':stack,'clist44':cl,'prog844':prog}
labels={'prog844':['Prog8','Prog8 main and byte arithmetic, unbounded ISO text / Python WASI'],'clist44':['CLIST','TSO CLIST variables and conditional command subset / Python WASI'],'sstak44':['SStak','SStak RPN, named memory, and literal interpolation / Python WASI'],'rsrpl44':['RSRPL','Romanian numerical variables and branch/loop subset / Python WASI']}
def program(text):
 return '%import textio\nmain {\nsub start() {\n'+text+'\n}\n}\n'
controls={
 'prog844':[(program('ubyte x = 6 * 7\ntxt.print_ub(x)'),'42'),(program('ubyte a = 66\na = a - 1\ntxt.chrout(a)'),'A'),(program('ubyte b = 250 + 9\ntxt.print_ub(b)'),'3'),(prog('blue "film"\n'),'blue "film"\n')],
 'clist44':[('PROC 0\nSET X = SI\nIF &X = SI THEN WRITE YES\nEXIT','YES\n'),('SET &A = abc\nWRITE &A &A\n','abc abc\n'),('SET N = BLUE\nIF &N NE BLUE THEN WRITE RED\nWRITE DONE','DONE\n')],
 'sstak44':[('6 7 * SHOW','42'),('2 DUP + sq REM sq LOAD : result Stack[ 0 ] :','result 4 '),('3 2 REP + SHOW','6'),(': hello world :','hello world ')],
 'rsrpl44':[('x = 3\ncat x > 0 {\narata x\nx = x - 1\n}','3\n2\n1\n'),('v = 6\ny = v * 7\nafiseaza y','42\n'),('x = 1\ndaca x > 2 {\narata 1\n}\naltfel {\narata 9\n}','9\n')]}
refs={'prog844':'prog8.readthedocs.io/en/latest/variables.html','clist44':'en.wikipedia.org/wiki/CLIST'}
negative={'prog844':program('txt.print_ub(x)'),'clist44':'WRITE &unset','sstak44':'DEL','rsrpl44':'arata z'}
def register(reg):
 for k,(name,_) in labels.items():
  reg(k,'python',['-B','/tools/spire48644a/main.py',k],controls[k],refs.get(k,'esolangs.org/wiki/'+name))
