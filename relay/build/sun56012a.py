# SPDX-License-Identifier: MIT
import collections,re
D='__INSERT_TABLE__'
source='0123456789abcdefX#."'
keys='abcdefghijklmnopqrst'
key=dict(zip(source,keys))
def commands(s):return s.translate(str.maketrans({c:'!'+x for c,x in key.items()}))
def snusp(d):return d.translate(str.maketrans({c:c+('#' if c.isdigit() else '.') for c in source[:17]}))
def count(name,n):return (']'+name)*n
def init(name,n):return count(name,n)+('\\'+name)*2
def label12(s):
 a,b=s.split(D)
 assert set(a+b)<=set(source)
 head=''.join(init(k,ord(c)) for c,k in key.items())
 return head+'\\z1)x\\y1'+commands(b)+'\\y1/x'+commands(a)+D+']y1'
# Label suffix execution wraps back to y1. This keeps the changing
# part between a fixed prefix and a three-character final call.
def forks12(s):
 a,b=s.split(D);assert b==']y1' and len(a)%2==1
 assert not set(a+b).intersection('6v.,^V<>')
 return '.'+a[::2]+D+a[1::2][::-1]+','
def dyn(d,k):
 c=commands(snusp(d))
 if k=='label12':return c
 # The collision is at A. The final call ]y1 straddles that cell.
 return c[1::2]+'yA1]'+c[::2][::-1]
def compact(s):
 # Compress repetitive static runs with XQuery replace. Tildes are absent from both streams.
 assert '~' not in s and "'" not in s
 rules=[]
 for n in (1024,128):
  w='!'*n
  if w in s:
   tag='~'+str(n)+'~'
   rules.append((tag,w))
   s=s.replace(w,tag)
 if len(s)>100000:
  chunks=collections.Counter(s[i:i+64] for i in range(0,len(s)-64,64))
  for i,(w,f) in enumerate(chunks.most_common(32)):
   if f<250 or not w.isalpha():continue
   tag='~K'+str(i)+'~'
   s=s.replace(w,tag);rules.append((tag,w))
 out="'"+s+"'"
 for a,b in reversed(rules):out="replace("+out+",'"+a+"','"+b+"')"
 return out
def xquery(s):
 a,b=s.split(D)
 return ("let $d := '"+D+"' return concat("+compact(a)+",translate(replace(replace($d,'([0-9])','$1#'),'([a-fX])','$1.'),'"+source.replace('"','&quot;')+"','"+keys+"'),'yA1]',replace($d,'[0-9a-fX]','!!'),"+compact(b)+")")
wrap=dict(forks12=forks12,label12=label12)
bridges=dict(xquery=xquery)
labels={'forks12':['Forks & Forks','One-dimensional collision and fork subset / C WASI'],'label12':['LABEL','Label jumps, calls, counters and repetition subset / C WASI']}
tests={'forks12':[('.ABxDC,','ACBD'),('.R_Q,','RQ'),('.AaB,.CcD,','ABCD')],
 'label12':[(init('a',65)+'!a','A'),(init('a',3)+init('b',66)+':a!b','BBB'),(init('c',67)+')x!a/x!c','C')]}
def register(reg):
 for k,r in [('forks12',68237),('label12',117758)]:reg(k,'sun56012a',[k],tests[k],'esolangs.org/w/index.php?oldid='+str(r))
