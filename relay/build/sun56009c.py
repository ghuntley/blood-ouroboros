from collections import Counter
D='__INSERT_TABLE__'
labels={'fishs09':['FishScript','Unit fish and doubling waves, fs.py semantics / WASI C']}
class Link(str):pass
def emit(n):
 if not n:return ''
 if n<=2:return '<>< '*n
 return emit(n//2)+'~ '+'<>< '*(n%2)
def table(s,k='fishs09'):
 return s.translate({ord(c):emit(ord(c))+'><> ' for c in set(s)})
def fish(s):
 assert s.endswith('\n')
 p=Link(D.join(map(table,s[:-1].split(D)))+'\n')
 p.raw=s[:-1]
 return p
wrap={'fishs09':fish}
def nile(p):
 keys='0123456789abcdefX'
 tokens='ghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWY'
 tokens=iter(list(tokens)+['Z'+x for x in tokens+keys])
 codes={c:c for c in keys}
 for c,_ in Counter(p.raw.replace(D,'')).most_common():
  if c not in codes:codes[c]=next(tokens)
 body=D.join(t.translate(str.maketrans(codes)) for t in p.raw.split(D))
 src='"'+body+'"'
 for c,t in reversed(codes.items()):
  src='replace('+src+',"'+t+'","'+table(c)+'")'
 return 'print('+src+')\n'
tests={'fishs09':[('<>< ~ ~ ~ ~ ~ ~ <>< ><>','A\n'),('<>< <>< <>< ~ ~ ~ ~ ><> <>< ~ ~ ~ ~ ~ ><>','0 \n'),('<>< ~ <>< ~ ~ ~ <>< ~ ~ ><>','d\n')]}
def register(reg):
 reg('fishs09','sun56009c',['fishs09'],tests['fishs09'],'github.com/williamistGitHub/FishScript-Interpreter/blob/6260ededa852b07963a72c2021f6cadf67f442ba/fs.py')
def gg(s):
 import json,re
 assert s.endswith('\n')
 terms=re.split(r'(\\{32,})',s[:-1])
 def var(n):return 'r'+str(n)
 def balanced(a):
  if len(a)==1:return a[0]
  m=len(a)//2
  return '('+balanced(a[:m])+'+'+balanced(a[m:])+')'
 n=max(map(len,terms[1::2]),default=1)
 prog='spawn {equip r0='+json.dumps(chr(92))+';'
 for j in range(1,n.bit_length()):prog+='equip '+var(j)+'='+var(j-1)+'+'+var(j-1)+';'
 parts=[]
 for j,t in enumerate(terms):
  if j%2:parts.extend(var(k) for k in range(len(t).bit_length()) if len(t)>>k&1)
  else:parts.append(json.dumps(t,ensure_ascii=False))
 return prog+'broadcast('+balanced(parts)+');}\n'
