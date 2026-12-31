# SPDX-License-Identifier: 0BSD
import atlas24f as old
D=old.D
chars=sorted(set('OUT 0123456789\n'))
cmd={ord(c):'0<'+str(i)+' ' for i,c in enumerate(chars,2)}
def value(n):
 if n==1:return '{%/%}'
 if n==2:return '%'
 return '{'+value(n//2)+'*%'+('+{%/%}' if n%2 else '')+'}'
init=''.join(str(i)+'<'+value(ord(c))+' ' for i,c in enumerate(chars,2))
def code(s):return s.translate(cmd)
def emit(s):
 t=old.Program(init+D.join(code(x) for x in s.split(D)))
 t.target=s.target
 return t
def dynamic(d):return code(old.expand(d))
def bridge(t):
 import atlas46a
 original=t.target
 symbols=set(original+'0123456789abcdefX')
 reserved=set('0< 123456789') & symbols
 def atom(c):
  return atlas46a.json.dumps(c) if 32<=ord(c)<127 else 'char('+str(ord(c))+')'
 entries=['var text = '+atlas46a.json.dumps(original)]
 for c in sorted(reserved):
  entries.append('text = text.replace('+atom(c)+', char('+str(ord(c)+128)+'))')
 for c in sorted(symbols):
  key=chr(ord(c)+128) if c in reserved else c
  entries.append('text = text.replace('+atom(key)+', "'+dynamic(c)+'")')
 entries.append('printraw("'+init+'", text)')
 return atlas46a.script(*entries)
wrap={'sets55':emit}
labels={'sets55':['()s','{}s variables, expressions and while loops / C WASI']}
negative='2<{'
def register(reg):reg('sets55','spr52055b',[],[('# 2<% [2,{0<2 2<{2-{%/%}}}]','21'),('0<'+value(65),'A'),('#0<{%+%*%}','6')],'esolangs.org/wiki/()s')
