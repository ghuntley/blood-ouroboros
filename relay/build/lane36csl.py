from functools import lru_cache
@lru_cache(None)
def number(n):
 if n==0:return '1-'
 if n==1:return '1'
 return number(n//2)+'D&'+('+' if n%2 else '')
@lru_cache(16384)
def emit(prev,n):
 build=number(n) if prev is None else '|'+number(n)
 if prev is not None:
  delta=n-prev
  if abs(delta)<len(build):build=('+' if delta>=0 else '-')*abs(delta)
  elif delta>0: build=min(build,number(delta)+'&',key=len)
  else:build=min(build,number(-delta)+'~_',key=len)
 return (build+'Dp')[::-1]+'E'
def csl(s):
 prev=None;parts=[]
 for c in s:
  n=ord(c)
  if n>65535:raise ValueError('CSL relay supports BMP characters')
  if c=='\n':parts.append('Ne');continue
  parts.append(emit(prev,n));prev=n
 return ''.join(parts)+'!\n'
wrap={"csl":csl}
labels={"csl":["CSL","independent QuickJS interpreter (closed input)"]}
def register(reg):
 reg('csl','qjs',['--std','--script','/tools/lane36csl-csl.js'],[('P&+1+1E!','4'),('ve\n P\n 1\n E\n !','1'),('NP*++1++++1E!','15\n'),('P1?-1E!','1')],'github.com/jammy-dodgers/CSL/tree/de14efd6ba03cdd61351c7e28a25e1c7d0568290')
