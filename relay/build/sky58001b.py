D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
class Program(str):pass
def atom(c):
 # Avoid spawning extra threads, avoid the four reserved letters of the upstream language.
 # Swapping leaves the previous register in the next visited cell, so adjust it to a no-op.
 if c=='0':return 'P\x01'+'+'*47+'O'
 if c=='\n':return 'P\x01'+'+'*9+'O'
 assert ord(c)<128
 spare='!jlqt>V^<[]{}()' + chr(34)+chr(39)+chr(92)
 op='\\/POIN+-'
 z=ord(c)
 while z<32 or chr(z) in spare:z+=1
 out='P'+chr(z)+'-'*(z-ord(c))+'O'
 while c in op:out+='+';c=chr(ord(c)+1)
 return out
def dyn(s,k):
 t=s.translate({ord(c):atom(c) for c in set(s)})
 return t.replace('\x01','ltl') if k=='ift5801' else t
def grid(s):
 t=Program('>'+D.join(dyn(v,'r2d5801') for v in s.split(D))+'¤')
 t.raw=s;return t
def toggle(s):
 t=Program('ljl'+s.replace('\x01','ltl'));t.raw=s.raw;return t
def nlr(t):
 # A single assignment holds both static sections and the table. The same
 # substitutions expand recurring characters in all three sections.
 codes={c:c for c in alpha+"xyzBCDEFGHIJKL"}
 codes[chr(92)]="!"
 def fixed(s):
  return s.translate({ord(c):codes.get(c,dyn(c,'ift5801')) for c in set(s)})
 src=D.join(map(fixed,t.raw.split(D)))
 swaps=[(v,dyn(c,'ift5801')) for c,v in codes.items()]
 assert not set(src).intersection(chr(34)+chr(92)+"[]{}()")
 for part,goal in zip(src.split(D),t.raw.split(D)):
  for code,seq in swaps:part=part.replace(code,seq)
  assert part==dyn(goal,'ift5801')
 return '>zljl>'+src+'"'+''.join('>x'+c+'">y'+v+'"$zzxy' for c,v in swaps)+'*z>n164".#n'
wrap={'ift5801':toggle,'r2d5801':grid}
bridges={'nlrnis':nlr}
transforms=set(wrap)
labels={'ift5801':['If(j)invert()if(l)change()if(q)input()if(t)output(x);','Two-cell inversion, selection and byte output / WASI C'],'r2d5801':['Reversible-2D','Horizontal forward execution, swap, 16-bit arithmetic, print / WASI C']}
bad={'ift5801':'q','r2d5801':'>PNO'}
def register(reg):
 reg('ift5801','sky58001b',['ift5801'],[('jt','\x01'),('jltlt','\0\x01'),('Hjjti','H\0i')],'esolangs.org/w/index.php?oldid=102278')
 reg('r2d5801','sky58001b',['r2d5801'],[('>PHOPiON¤','Hi\n'),('>PA++O-O¤','CB'),('>+OPOO¤','\x01O')],'esolangs.org/w/index.php?oldid=75218')
