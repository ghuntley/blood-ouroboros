import re
def script(body):return '~~~\n'+body+'\n~~~\n'
def encode(s):
 lines=['FALSE !RewriteUnderscores']
 for t in re.findall(r'\S+|\s',s):
  if t.isspace():lines.append('#%d c:put'%ord(t));continue
  i=0
  while i<len(t):
   j=i+384
   marker=t.find('__INSERT_TABLE__',max(i,j-15),j+16)
   if i<marker<j:j=marker
   lines.append("'"+t[i:j]+' s:put');i=j
 return script('\n'.join(lines))
wrap={'retroforth':encode}
labels={'retroforth':['retroforth','RetroForth Nga definitions, quotations and string sigils / CPython WASI']}
controls=[(script(':square dup * ; #7 square n:put nl'),'49\n'),(script('#3 [ $a c:put ] times sp #7 #2 - n:put'),'aaa 5'),(script('#2 #3 < [ \'yes_indeed s:put ] if'),'yes indeed'),(encode('" A_b\nX\t#45\\'),'" A_b\nX\t#45\\')]
def register(reg):
 reg('retroforth','python',['-B','/tools/nova23a.py'],controls,'https://retroforth.org/nga/docs/Glossary.txt')
