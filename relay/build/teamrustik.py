from json import dumps
def icelang(s):
 assert s.endswith('\n')
 s=s[:-1]
 import re
 # A balanced expression avoids a deep parser stack and long left-associated copies.
 pieces=re.split(r'(\\{32,})',s)
 def emit(i,j):
  if j==i+1:
   if i%2:return dumps(chr(92))+'*'+str(len(pieces[i]))
   return "".join(c if c.isascii() else chr(92)+"u{"+format(ord(c),"x")+"}" for c in dumps(pieces[i],ensure_ascii=False))
  k=(i+j)//2
  return '('+emit(i,k)+'+'+emit(k,j)+')'
 literal=emit(0,len(pieces))
 return 'println('+literal+');\n'
wrap={'icelang':icelang}
labels={'icelang':['Icelang','ijchen/icelang']}
def register(reg):
 reg('icelang',"teamrustik",[],[('println([6,7][0] * 7);', '42\n'), ('println("Hi");', 'Hi\n'), ('println("a\\nb");', 'a\nb\n')],'github.com/ijchen/icelang')
