from itertools import pairwise
from collections import Counter
import string
D='__INSERT_TABLE__'
labels={'quef03':['Queuefuck','Integer FIFO, rotation, duplication and dequeue-controlled loops / C WASI'],'snub03':['Snub','Line-parity accumulator, skip and ASCII emission / C WASI']}
start={'quef03':'.','snub03':''}
def diff(n,k):
 if k=='quef03':return ('+' if n>=0 else '-')*abs(n)+'";'
 return '&'*n+'!\n\n' if n>=0 else '\n'+'/'*(-n)+'!\n'
cells={k:[diff(n,k) for n in range(-255,256)] for k in labels}
def table(d,k):
 v=d.encode();a=cells[k]
 return start[k]+''.join(a[y-x+255] for x,y in pairwise(b'\0'+v))+('/' if k=='quef03' else '\n'+'/'*(v[-1] if v else 0)+'\n')
class Code(str):pass
def link(s,k):
 p=Code(D.join(table(t,k) for t in s.split(D))+'\n')
 p.raw=s;p.k=k
 return p
wrap={k:lambda s,k=k:link(s,k) for k in labels}
def pack(s,tag='QQQQQ',prefix='vv'):
 # Use single-character aliases for frequent bytes whose escapes would be copied repeatedly.
 def lit(v):return 'String.fromCharCode('+','.join(str(ord(c)) for c in v)+')'
 s=s.encode().decode('latin1')
 assert not tag or tag not in s
 s=s.replace(D,tag+D+tag)
 common=['xy'*64,'xy'*16,'xy'*4,'z'*128,'z'*24,'gghhhgg'*8,'gggghhh'*4,'gggghhh',chr(92)*32,chr(92)*8,chr(92)*2,'DCIHGEBA','LMFFK','~~R3KB'*8,'~~R3KB'*2,'~~R3KB','~'*8]
 extra=sorted(set(s)-set(string.ascii_letters+string.digits+'_'))
 changes=[]
 for i,t in enumerate(common+extra):
  if t not in s:continue
  key=prefix+str(i)+'w'
  assert key not in s,key
  s=s.replace(t,key)
  changes.append((key,t))
 text="'"+s+"'"
 for key,t in reversed(changes):
  text+=".replaceAll('"+key+"',"+lit(t)+")"
 return text
def parent(p):
 k=p.k
 text=pack(p.raw) if k=='quef03' else pack(p.raw,'QTQTTQ','VkQ')
 calc="s.split('').map((c,i,w)=>c.charCodeAt(0)-(i?w[i-1].charCodeAt(0):0))"
 if k=='quef03':
  body="'.'+"+calc+".map(d=>(d<0?'-'.repeat(-d):'+'.repeat(d))+String.fromCharCode(34,59)).join('')+'/'"
  return 'component Relay { render { return '+text+".split('QQQQQ').map(s=>"+body+").join(''); } } console.log(Relay());\n"
 body=calc+".map(d=>d<0?String.fromCharCode(10)+'/'.repeat(-d)+'!'+String.fromCharCode(10):'&'.repeat(d)+'!'+String.fromCharCode(10,10)).join('')+String.fromCharCode(10)+'/'.repeat(s.length?s.charCodeAt(s.length-1):0)+String.fromCharCode(10)"
 return 'kocaaghi('+text+".split('QTQTTQ').map(s=>"+body+").join(''));\n"
hosts=dict(lsxlang=parent,maduralang=parent)
def register(reg):
 reg('quef03','sun56003a',['quef03'],[('.'+'+'*65+'";+;','AB'),('.++.+++^;;','\x04\x01'),('.+++"[-"]','')],'esolangs.org/w/index.php?title=Queuefuck&oldid=192503')
 reg('snub03','sun56003a',['snub03'],[('&'*65+'!','A'),('&'*67+'!\n//!','CA'),('&'*64+'*&&\n&\n&!','A')],'esolangs.org/w/index.php?title=Snub&oldid=157541')
