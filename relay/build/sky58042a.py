import json,re
D='__INSERT_TABLE__'
q=json.dumps
class Program(str):pass
rows=[" \n0123456789ABC","DEFGHIJKLMNOPQR","STUVWXYZabcdefg","hijklmnopqrstuv","wxyz.,?!   +-*/","\\^@# %&()=\"':;_","~`|         $  ","{}    []  <>   "]
chars={ord(c):16*i+j for i,r in enumerate(rows) for j,c in enumerate(r) if c!=' ' or i+j==0}
assert set(chars)==set(range(32,127))|{10}
alph=list(dict.fromkeys([*map(ord,'0123456789abcdefX'),*chars]))
def path(i):return bin(i+1)[3:]
def tree():
 start=''
 lut={}
 for i,c in enumerate(alph):
    p=path(i)
    steps=''.join('rv' if x=='1' else 'lv' for x in p)
    start+=steps+'+'*chars[c]+'^'*len(p)
    lut[c]=steps+'.'+'^'*len(p)
 return start,lut
def reverse():
 names={c:'X'+chr(65+c//26)+chr(65+c%26) for c in range(128)}
 return ''.join(k+'+'+str(c)+' ' for c,k in names.items()),{c:'PUT'+k+' ' for c,k in names.items()}
codes={'foursky42':tree(),'revsky42':reverse()}
def table(d,name):
 assert set(map(ord,d))<=codes[name][1].keys(),set(map(ord,d))-codes[name][1].keys()
 return d.translate(codes[name][1])
def stage(s,name):
 t=Program(codes[name][0]+D.join(table(p,name) for p in s.split(D)))
 t.raw=s
 return t
wrap={n:(lambda s,n=n:stage(s,n)) for n in codes}
def fac(z):
 import tinyesot
 pre,lut=codes['revsky42']
 body=tinyesot.wrap['factor'](z.raw).split(' ; ',1)[1].removesuffix('write\n')
 return 'USING: io kernel sequences splitting ; '+q(pre)+' write { '+' '.join(map(q,lut.values()))+' } '+body+'[ over nth write ] each drop\n'
def gosu(z):
 pre,lut=codes['foursky42']
 out=['var a = new String[] {'+','.join(q(lut.get(i,'')) for i in range(128))+'}','System.out.print('+q(pre)+')','var s = ""']
 for i in range(0,len(z.raw),8192):
    s=q(z.raw[i:i+8192]).replace('${','$" + "{').replace('<%','<" + "%')
    out+=['s = '+s,'for (c in s.toCharArray()) { System.out.print(a[c as int]) }']
 return '\n'.join(out)+'\n'
prior={'factor':fac,'gosu':gosu}
pairs=[('factor','revsky42','mattie'),('gosu','foursky42','clu')]
labels={'revsky42':['REVERSE','Directional instruction VM with character and signed variables / C WASI'],'foursky42':['Fourest','Navigable binary tree and EUCS output / C WASI']}
refs={'revsky42':'esolangs.org/w/index.php?title=REVERSE&oldid=36827','foursky42':'esolangs.org/w/index.php?title=Fourest&oldid=190943'}
controls={'revsky42':[('VA+6 VA*7 PUTVA',' 42'),('XA+193 PUTXA XA+1 PUTXA','AB'),('XA+66 SKIP PUTXA REVERSE<XA','B'),(stage('Hi','revsky42'),'Hi')],'foursky42':[('<++^>+++^lv.^rv.','01'),('++++.-.','21'),('+++<++++^.','1'),('rv++++++++++++.','A'),(stage('hello','foursky42'),'hello')]}
negative={'foursky42':'^','revsky42':'XA/0'}
def register(reg):
 import tinyesot,atlas48b
 for k in labels:reg(k,'sky58042a',[k],controls[k],refs[k])
 def adapt(k,v,a,tests,ref):
    if k in prior:
        n=next(name for p,name,t in pairs if p==k)
        x=stage('Hi',n)
        reg(k,'python',['-B','/tools/sky58042a.py',k],tests+[(prior[k](x),str(x))],ref)
 for m in (tinyesot,atlas48b):m.register(adapt)
