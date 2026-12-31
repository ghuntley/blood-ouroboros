D='__INSERT_TABLE__'
class Source(str):pass
def emit(s):return ''.join('\n  +'+c for c in s[::-1])
def table(s):return emit(s.translate({i:'='+chr(i)+'!_' for i in range(128)}))
def encode(s):
 assert s and not any(x in s for x in '\r\n~') and not s.startswith(D)
 p=Source('`@<'+D.join(emit(x) for x in s[1:].split(D)[::-1])+'\n  @'+s[0]+'\n~ ^')
 p.raw=s
 return p
controls=[(encode('hello'),'hello'),('~ V\n  @7\n  *6\n`$<','42'),('`@<\n  -\n  +b\n  @a\n~ ^','a'),('~ V\n  @4\n  +5\n  $x\n  &x\n`$<','9')]
bad='~ >'
# registered
wrap={'laser23':encode}
labels={'laser23':['Laser','Laser two-dimensional beam, mirrors, color strings, brightness arithmetic, variables, comparisons and directional output subset / CPython WASI']}
def register(reg):reg('laser23',"python",["-B","/tools/sun56023a.py"],controls,'esolangs.org/w/index.php?title=Laser&oldid=74675')
