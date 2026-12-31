D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
class Source(str):pass
def table(d):return d.translate({ord(c):c+'\n' for c in alpha})
one='v>>>>>v<<<<<'
zero='v>>>>>>>vv<<v<<<<<'
def encode(s):
 pre='DEF_T\n'+one+'\nEND\nDEF_F\n'+zero+'\nEND\n'
 def define(k,code):return 'DEF_'+k+'\n'+code+'END\n'
 slots=iter('ABCDEGHJKLMNPRSUVWYZghijklmnoprstuwxyz!#$%&()*+,-.:;=?@[]_{}|~')
 labels={}
 for c in sorted(set(s.replace(D,'')+'\n zabcdefghijklmnopq')):
  key=next(slots,'B'+str(ord(c)))
  pre+=define(key,''.join(('T' if b=='1' else 'F')+'\n' for b in format(ord(c),'08b')))
  labels[c]=key+'\n'
 calls={ord(c):labels[c] for c in labels}
 from collections import Counter
 chunks={}
 for i,key in enumerate(alpha):
  chunk=chr(97+i)+' z\n'
  pre+=define(key,chunk.translate(calls))
  chunks[chunk]=key+'\n'
 parts=[t.splitlines(keepends=True) for t in s.split(D)]
 for chunk,count in Counter(t for part in parts for t in part).most_common():
  if count<4:break
  if chunk in chunks:continue
  key=next(slots,None)
  if not key:break
  pre+=define(key,chunk.translate(calls))
  chunks[chunk]=key+'\n'
 program=D.join(''.join(chunks.get(t) or t.translate(calls) for t in part) for part in parts)
 p=Source(pre+'BOOT\n'+program+'O\n');p.raw=s
 return p
controls=[('BOOT\n'+zero+one+zero*5+one+'O','A'),('DEF_Z\n'+zero+'\nEND\nBOOT\nZ\n'+one*7+'O','\x7f'),('BOOT\n'+zero+one+zero*4+one+zero+'O'+zero+one+zero*3+one*2+zero+'O','BF')]
bad='BOOT\nv>>>>>vO'
# registered
wrap={'factory23':encode}
labels={'factory23':['Factory','Factory bit production, moving claw, storage, inversion, AND, shipping and functions subset / CPython WASI']}
def register(reg):reg('factory23',"python",["-B","/tools/sky58023b.py"],controls,'esolangs.org/w/index.php?title=Factory&oldid=95740')
