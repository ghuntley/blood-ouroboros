from spire48606d import htable,quote,alpha,names,pipeline
from arc49755c import encode as sol
D='__INSERT_TABLE__'
glyphs='0123456789ABCDEF'
words='ABCDEFGHIJKLMNOP'
def encode(d):
 return htable(d).translate(str.maketrans(glyphs,words))
def emits(c):return sol(quote(c))
def body(t):return ''.join(str(ord(c))+' .. ' for c in t)
def encodepart(t):
 text=[];i=0
 while i<len(t):
  if t.startswith('[$',i) and t[i+2] in glyphs and t.startswith('$!$',i+3):
   text.append(words[glyphs.index(t[i+2])]+' ');i+=6
  else:text.append(body(t[i]));i+=1
 return ''.join(text)
keys='abcdefghijklmnopq'
def emit(s):
 defs=''.join(': '+w+' '+body(emits(c))+'; ' for w,c in zip(words,glyphs))
 defs+=''.join(': '+w+' '+' '.join(encode(c))+' ; ' for w,c in zip(keys,alpha))
 return defs+D.join(map(encodepart,s.split(D)))
def dynamic(d):return ' '.join(d.translate(str.maketrans(alpha,keys)))+' ' if d else ''
def xproc(s):
 l,r=s.split(D)
 expr='replace(translate(.,"'+alpha+'","'+keys+'"),"(.)","$1 ")'
 return pipeline(D,'concat("'+l+'",'+expr+',"'+r+'")').replace(chr(34),'&quot;')+'\n'
def table(d,n):
 if n=='maentwrog':return dynamic(d)
 return sol(quote(htable(d)))
wrap={'maentwrog':emit}
labels={'maentwrog':['Maentwrog','Stack arithmetic, functions, variables and prefixes / CPython WASI']}
negative='3 + .'
def register(reg):
 reg('maentwrog','python',['-B','/tools/arc49755d/main.py'],[
 (': double dup + ; 21 double .','42\n'),('*n 5 =n n 3 * .','15\n'),('66 65 2 $..','AB'),(': count dup . 1 - dup ; 3 dup [count','3\n2\n1\n')],'esolangs.org/wiki/Maentwrog')
