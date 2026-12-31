from json import dumps
from goteaml import line
def m28(s):
 return '(print '+dumps(line(s))+')\n'
def xxhyper(s):
 return 'import std.io; void main() { io.print('+dumps(s,ensure_ascii=False)+'); }\n'
def rlang(s):
 import re
 # Encode backslash runs before quoting. Decode the largest runs last.
 sizes=(262144,16384,1024,64,8,1)
 markers={k:'~u'+str(i)+'~' for i,k in enumerate(sizes)}
 assert all(m not in s for m in markers.values())
 def pack(match):
  count=len(match.group())
  parts=[]
  for k in sizes:
   q,count=divmod(count,k)
   if q:parts.append(markers[k]*q)
   if not count:break
  return ''.join(parts)
 body=re.sub(r'\\+',pack,s)
 pre='';tail='';undo=[]
 for c,m in [(chr(34),'~uQ~'),(chr(39),'~uA~'),(chr(10),'~uN~'),(chr(9),'~uT~')]:
  if c not in body:continue
  assert m not in body
  body=body.replace(c,m)
  undo.append((m,c))
  pre="gsub('"+m+"',intToUtf8("+str(ord(c))+"),"+pre
  tail+=',fixed=TRUE)'
 for k in reversed(sizes):
  m=markers[k]
  if m not in body:continue
  undo.append((m,chr(92)*k))
  pre="gsub('"+m+"',strrep(intToUtf8(92),"+str(k)+"),"+pre
  tail+=',fixed=TRUE)'
 # Reject accidental marker collisions, including across replacements.
 check=body
 for m,value in undo:check=check.replace(m,value)
 assert check==s
 return "cat("+pre+"'"+body+"'"+tail+")\n"
wrap={'m28':m28,'xxhyper':xxhyper}
labels={'m28':['M28','mmichie/m28'],'xxhyper':['XX','eosproject/xxc']}
def register(reg):
 reg('m28','goteamdum28',[],[('(print (* 6 7))','42\n'),(m28('abc\n'),'abc\n')],'github.com/mmichie/m28')
 reg('xxhyper','goteamduxxhyper',[],[('import std.io; string label() { "abc"; } void main() { io.print(label(),label()); }','abcabc'),(xxhyper('abc\n'),'abc\n')],'github.com/eosproject/xxc')
