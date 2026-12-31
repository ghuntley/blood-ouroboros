# SPDX-License-Identifier: 0BSD
import json
D='__INSERT_TABLE__'
head='sub[a,b]{b=0>a,sub(dec(a),dec(b))}main{p}p[i]{'
class Source(str):pass
def cases(x):
 return ''.join(''.join('i='+str(i)+ '>'+str(x[i])+',' for i in range(j,min(j+32768,len(x)))) for j in range(0,len(x),32768))
def encode(s):
 return cases(s.encode())+'e(sub(i,'+str(len(s.encode()))+'))'
def emit(s):
 l,r=s.split(D)
 t=Source(head+cases(l.encode())+'d(sub(i,'+str(len(l.encode()))+'))}d[i]{'+D+'}e[i]{'+cases(r.encode())+'0}\n')
 t.raw=s;return t
def xae(s):
 l,r=s.raw.split(D)
 q=lambda t:json.dumps(t,ensure_ascii=False)
 def batch(n):
  vals=','.join('"i=",i+'+str(j)+',">",a[i+'+str(j)+'],","' for j in range(n))
  return 'while i+'+str(n-1)+' < n {push(z,join(['+vals+']));i=i+'+str(n)+'};'
 fn='fn tab(t){let a=bytes(t);let n=len(a);let i=0;let z=[];'+batch(16)+batch(1)+'return join(z)};'
 return fn+'let y="'+D+'";say join(['+q(head)+',tab('+q(l.encode().decode('latin1'))+'),'+q('d(sub(i,'+str(len(l.encode()))+'))}d[i]{')+',tab(y),"e(sub(i,",len(y),"))}e[i]{",tab('+q(r.encode().decode('latin1'))+'),"0}"])\n'
wrap={'aret16':emit}
hosts={'xae':xae}
names={'xae':'aret16'}
labels={'aret16':['A returns a','Case functions, recursion and function-valued output / C WASI']}
controls={'aret16':[('main{inc(41)}','42'),('add[x,y]{y=0>x,add(inc(x),dec(y))}main{add(3,4)}','7'),('p[i]{i=0>72,i=1>105,0}main{p}','Hi'),('f[x,y]{y=0>x,f(dec(x),dec(y))}main{f(9,6)}','3')]}
negative={'aret16':'main{nope(3)}'}
def enc(d,k):return encode(d)
def register(reg):reg('aret16','sky58016b',['aret16'],controls['aret16'],'esolangs.org/w/index.php?oldid=88197')
ABC='0123456789abcdefX'
