import string,collections
D='__INSERT_TABLE__'
A='0123456789abcdefX'
class Src(str):pass
values={i:str(i) for i in range(10)}
for size in range(2,10):
 for i,x in list(values.items()):
  if len(x)+1==size:values.setdefault(i+48,x+'a')
  for j,y in list(values.items()):
   if len(x)+len(y)+1==size:
    for n,s in [(i+j,'+'),(i*j,'*'),(i-j,'-')]:
     if 0<=n<=255:values.setdefault(n,x+y+s)
code={i:values[i]+'.' for i in range(128)}
def dyn(d,k):return d.translate(code)
def enc(s):
 assert s.isascii()
 x=Src(D.join(dyn(a,None) for a in s.split(D))+'\n<'+'x'*96000000+'\n')
 x.raw=s
 return x
def gandu(x):
 if not isinstance(x,Src):
  import goteamfk
  return goteamfk.gandu(x)
 def expr(body,ops):
  return 'badal('*len(ops)+"'"+body+"'"+''.join(",'"+k+"','"+v+"')" for k,v in ops)
 def pack(t):
  keys=string.ascii_letters[1:40]
  mapping=dict(zip((k for k,n in collections.Counter(t).most_common()),keys))
  table={ord(c):mapping.get(c,code[ord(c)]) for c in set(t)}
  return expr(t.translate(table),[(mapping[c],code[ord(c)]) for c in mapping])
 before,after=x.raw.split(D)
 m=dict(zip(A,string.ascii_uppercase))
 dynamic=expr(D,list(m.items())+[(m[c],code[ord(c)]) for c in A])
 return ("Jai Shree Ram shuru kar { bol("+pack(before)+"+"+dynamic+"+"+pack(after)+"+'\\n<'+'x'*96000000) } Jai Hind\n").replace(chr(39),chr(34))
wrap={'rhomb19':enc}
overrides={'gandu':gandu}
labels={'rhomb19':['Rhombitrihexagonal','Alternating turns on fresh tiles, signed stack arithmetic / CPython WASI']}
reject={'rhomb19':'7q.\n<xx'}
def register(reg):
 reg('rhomb19','python',['-B','/tools/sky58019c/main.py'],[
 ('89*.5aa.\n<'+'x'*70,'He'),
 ('1a.2a.\n>xxxxx','12'),('89*.\n<',''),('3a:.1+.\n<xxxxxx','34')],
 'esolangs.org/w/index.php?title=Rhombitrihexagonal&oldid=179129')
