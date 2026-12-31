def memec(s):
 assert s.endswith('\n') and '"' not in s
 return 'moo "'+s[:-1]+'"\n'
wrap={'memec':memec}
labels={'memec':['MemeLang (cyberworrier8088)','cyberworrier8088/memeLang']}
def register(reg):
 reg('memec','teamrustmemec',[],[('cook a = 6; moo a * 7','42\n'),('let i = 1; while i < 4 { print i; i = i + 1; }','1\n2\n3\n'),(memec('a\\b\nc\n'),'a\\b\nc\n')],'github.com/cyberworrier8088/memeLang')
import re
def rq(s):
 def q(c):return (r'\x%02x'%ord(c) if ord(c)<128 else r'\u%04x'%ord(c) if ord(c)<65536 else r'\U%08x'%ord(c))
 return re.sub('__INSERT_TABLE__|__L__|__R__|.',lambda m:m[0] if len(m[0])>1 else q(m[0]),s,flags=re.S)+'\n'
