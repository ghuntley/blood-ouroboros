import json
import ivy50621a as orig
D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
# UGGA uses a single reusable neighbor, reached and restored on each command.
def unit(c):
 if c in '[]!%@:=-&"':
  v=ord(c)
  while chr(v) in '[]!%@:=-&"':v+=1
  return '['+chr(v)+'-'*(v-ord(c))+'@]'
 return '['+c+'@]'
def ug(t):
 return t.translate({i:unit(chr(i)) for i in range(128)})
def ugga(s):
 assert s.isascii()
 return D.join(map(ug,s.split(D)))
def nano(s):
 # Factor the static sections independently of the inserted table.
 prefix,suffix=s.split(D)

 def revert(p):
  n=0;out=[]
  while n<len(p):
   end=p.index('@]',n)+2
   x=chr(ord(p[n+1])-(end-n-4))
   assert p[n:end]==unit(x)
   out.append(x);n=end
  return ''.join(out)
 l,r=revert(prefix),revert(suffix)
 lines=['t = array(128)','d = array(128)']
 for c in sorted(set(l+r)):lines+=['t['+str(ord(c))+'] = '+json.dumps(unit(c))]
 for c in alpha:lines+=['d['+str(ord(c))+'] = '+json.dumps(table(c))]
 def loop(s,k):return 'for item in '+json.dumps(s)+'\n print '+k+'[ord(item)]\nend'
 lines += [loop(l,'t'),loop(D,'d'),loop(r,'t')]
 return '\n'.join(lines)+'\n'
def table(d):
 return d.translate({ord(c):ug(orig.encode(c,'elang21')) for c in alpha})
wrap={'ugga':ugga}
labels={'ugga':['UGGA','Five-bank character machine / C WASI']}
def register(reg):
 reg('ugga','spr52015a',['ugga'],[('[h@[i@','hi'),('a::@','c'),('A!x%@[b@]@','AbA')],'esolangs.org/w/index.php?title=UGGA&oldid=92343')
