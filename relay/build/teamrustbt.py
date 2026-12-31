import re
def stap(s):
 assert s.endswith('\n') and '"' not in s and chr(92) not in s
 return '(pl "'+s[:-1]+'")'
def rail(s):
 assert '"' not in s and chr(92)+'n' not in s and '\n' not in s
 return '"'+s+'" p'
def diatom(s):
 def escape(c):
  return c if 32<=ord(c)<=126 and c not in '"\'\\' else chr(92)+'x%02x'%ord(c)
 return "print('"+''.join(map(escape,s))+"')"
def lang(s):
 assert '}}}' not in s
 return 'fn.print({{{'+s.replace('"','}}}'+chr(92)+'u{22}{{{')+'}}})\n'
def ile(s):
 assert s.endswith('\n') and '"' not in s
 assert not re.search(r'\\[nt]',s)
 # The Ile lexer consumes only the first backslash in each run.
 return 'println("'+re.sub(r'\\+',lambda m:chr(92)+m[0],s[:-1])+'");' 
wrap=dict(rail=rail,stap=stap,diatom=diatom,lang=lang,ile=ile)
labels={'rail':['Rail','rail-lang'],'stap':['Stap','stap-lang on Rail']}
def register(reg):
 reg('rail','teamrustbt',['rail'],[('6 7 * p','42'),('"Hi" p','Hi')],'github.com/hiljusti/rail')
 reg('stap','teamrustbt',['stap'],[('(p (* 6 7))','42'),('(p "Hi")','Hi')],'github.com/hiljusti/stap')
