def line(s):
 assert s.endswith('\n')
 return s[:-1]
def pd(s):return '"'+line(s).replace('\\','\\\\').replace('"','\\"')+'"\n'
def jelly(s):
 assert s.isascii()
 return '“'+s.replace('\n','¶')+'”\n'
def add(s):
 # Add++ removes semicolon comments before it parses quotes.
 # Seriously reads literal text until the first double quote.
 def emit(c):
  if c=='\\':return '\\\\'
  if 32<=ord(c)<=126 and c not in ("'",'"',';'):return c
  if ord(c)<256:return '\\x%02x'%ord(c)
  return '\\u%04x'%ord(c)
 return "x:'"+''.join(map(emit,line(s)))+"'\nO\n"
def serious(s):
 assert '"' not in s
 return '"'+line(s)+'"\n'
wrap=dict(paradoc=pd,jelly=jelly,addpp=add,seriously=serious)
rows=[
('paradoc','Paradoc','betaveros/paradoc','6 7*','8 4+'),
('seriously','Seriously','Mego/Seriously','67*','84+'),
('jelly','Jelly','DennisMitchell/jelly','6×7','8+4'),
('addpp','Add++','cairdcoinheringaahing/AddPlusPlus','x:6\n*7\nO','x:8\n+4\nO')]
labels={k:[n,repo+' / CPython'] for k,n,repo,*_ in rows}
def register(reg):
 for k,n,repo,a,b in rows:
  end='' if k=='jelly' else '\n'
  reg(k,'python',['-B','/tools/pygolf/main.py',k],[(a,'42'+end),(b,'12'+end)],'github.com/'+repo)
