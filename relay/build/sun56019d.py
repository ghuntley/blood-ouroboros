import json,string
D='__INSERT_TABLE__'
A='0123456789abcdefX'
K=28000000
class Source(str):pass
def dyn(s,k):return '.'+'.'.join(s) if s else ''
def path(s,width):
 assert s.endswith('\n') and s.count('\n')==1 and '!' not in s
 return '!'+D.join(dyn(t,None) for t in s.split(D))+' '*width+'/\n'+' '*(width*2)+'!\n'
def enc(s):
 x=Source(path(s,K));x.raw=s;return x
def renixx(x):
 from goteamfn import renixx as normal
 if not isinstance(x,Source):return normal(x)
 t=x.raw
 base=normal(t)[6:-2]
 def q(c):return json.dumps(c,ensure_ascii=False).replace('{',chr(92)+'{')
 chars=['.']+sorted(set(t[:-1].replace(D,'')+A)-{'.'})
 return 'print("!" + '+base+''.join('.replace('+q(c)+','+q('.'+c)+')' for c in chars)+' + ".\\n" + " " * '+str(K)+' + "/\\n" + " " * '+str(2*K)+' + "!")\n'
wrap={'trajedy19':enc}
overrides={'renixx':renixx}
labels={'trajedy19':['Trajedy','Rational grid ray tracing, beacons, mirrors and character output / CPython WASI']}
reject={'trajedy19':'!!'}
def register(reg):
 reg('trajedy19','python',['-B','/tools/sun56019d/main.py'],[('.\n A','A'),('.\n B\n  .\n   C','BC'),('  \n .\n  #','#'),(path('ok\n',14),'ok\n')],'esolangs.org/w/index.php?title=Trajedy&oldid=150224')
