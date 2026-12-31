from json import dumps
def earth(s):
 assert s.endswith('\n')
 s=s[:-1]
 literal=dumps(s,ensure_ascii=False)
 markers='~#&'
 if s.count(chr(92))>1024 and not any(m in s for m in markers):
  # Only compress literals, with markers excluded from the hex/X relay table.
  for n,m in zip((64,8,1),markers):
   s=s.replace(chr(92)*n,m)
  literal=dumps(s,ensure_ascii=False)
  for n,m in zip((64,8,1),markers):
   repl=dumps(chr(92)*n)
   literal='replace('+literal+',"'+m+'",'+repl+')'
 return 'yaz('+literal+')\n'
wrap={'earth':earth}
labels={'earth':['Earth','MahmutSibal/earth-lang']}
def register(reg):
 reg('earth',"teamrustig",[],[('değişken x = 6\nyaz(x * 7)', '42\n'), ('yaz("Hi")', 'Hi\n'), ('yaz("a\\nb")', 'a\nb\n')],'github.com/MahmutSibal/earth-lang')
