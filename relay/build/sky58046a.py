# SPDX-License-Identifier: 0BSD
D='__INSERT_TABLE__'
class Src(str):pass
def table(d,k):return d.translate(codes(alphabet))
labels,refs,controls,wrap,bad={},{},{},{},{}
def register(reg):
 for k in labels:reg(k,'sky58046a',[k],controls[k],refs[k])
import json
alphabet='0123456789abcdefX'
start='ENTER BATHROOM\nRIP\nDISCARD\n'
def trits(n):
 return ('ADD\n'+'WIPE\n'*(n%3))+('ADD\nPULL\n'+'WIPE\n'*((n//3)%3) if n>=3 else '')+('ADD\nPULL\n'+'WIPE\n'*((n//9)%3) if n>=9 else '')+('ADD\nPULL\n'+'WIPE\n'*((n//27)%3) if n>=27 else '')+('ADD\nPULL\nWIPE\n' if n>=81 else '')+'RIP\nTRASH\n'
def codes(chars):
 return {ord(c):f'COPY {i}\nFLUSH\n' for i,c in enumerate(chars)}
def tppl(s):
 assert s.isascii()
 keys=alphabet+''.join(sorted(set(s.replace(D,''))-set(alphabet)))
 a=codes(keys)
 prefix=start+''.join(trits(ord(c)) for c in keys)
 x=Src(prefix+D.join(t.translate(a) for t in s.split(D))+'EXIT\n')
 x.payload=(prefix,keys,s)
 return x
def arc(x):
 prefix,keys,s=x.payload
 from collections import Counter
 q=json.dumps
 a=codes(keys)
 out=[]
 for v,t in zip(('pre','post','body'),(*s.split(D),D)):
  cs=alphabet if t==D else [c for c,n in Counter(t).most_common()]
  safe='ghijklmnopqrstuvwxyABDEGIJKMNRTVWXabcdef'
  mask=dict(zip(cs,list(safe)+[':'+k for k in safe]+[';'+k for k in safe]))
  if t==D:mask={c:':'+chr(65+i) if c.isdigit() else c for i,c in enumerate(cs)}
  body=' #'+D+'# ' if t==D else t.translate(str.maketrans(mask))
  pairs=[(' #',''),('# ','')]+[(c,mask[c]) for c in cs if c.isdigit()] if t==D else []
  if t!=D:
   for mark in '6789245130':
    key,num=Counter(body[i:i+2] for i in range(len(body)-1)).most_common(1)[0]
    if num<200:break
    body=body.replace(key,mark);pairs.insert(0,(mark,key))
   for width in [96,32,16,8,4]:
    for pattern,n in Counter(body[i:i+width] for i in range(0,len(body),width)).most_common(20):
     if '?' in pattern or n<80 or len(pairs)>=len(safe):continue
     key='?'+safe[len(pairs)]
     body=body.replace(pattern,key);pairs.insert(0,(key,pattern))
  out.append('let mut '+v+' = '+q(body))
  pairs.extend((mask[c],a[ord(c)]) for c in sorted(reversed(cs),key=lambda c:-len(mask[c])))
  for k,r in pairs:out.append(v+' = replace('+v+','+q(k)+','+q(r)+')')
 return '\n'.join(out)+'\nprint('+q(prefix)+' + pre + body + post + "EXIT")\n'
wrap['tppl46']=tppl
labels['tppl46']=['TPPL','Ternary roll, sequence storage and ASCII / WASI C']
controls['tppl46']=[
 ('ENTER BATHROOM\nWIPE\nWIPE\nCLEAN\nRIP\nFLUSH\nEXIT','\x01'),
 ('ENTER RESTROOM\nWIPE\nADD\nPULL\nWIPE\nRIP\nTRASH\nCOPY 0\nFLUSH\nTAKE 0\nFLUSH\nEXIT','\x04\x04'),
 ('ENTER RESTROOM\nWIPE\nRIP\nAPPEND\nADD\nPULL\nWIPE\nWIPE\nRIP\nFLUSH\nEXIT','\x07')]
bad['tppl46']='ENTER BATHROOM\nCLEAN\nEXIT'
refs['tppl46']='esolangs.org/w/index.php?title=TPPL&oldid=55594'
