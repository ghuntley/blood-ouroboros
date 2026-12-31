import re
head='OBJ\n  pst : "Parallax Serial Terminal"\nPUB main | p, i, x\n  pst.Start(115200)\n'
def literal(s):
 return 'string('+','.join('"'+t+'"' if t[0] not in '"\r\n' else str(ord(t)) for t in re.findall('[^"\\r\\n]+|["\\r\\n]',s))+')'
def emit(s):
 if not hasattr(s,'payload'):return head+'  pst.Str('+literal(s)+')\n'
 prefix='  pst.Str(string("(print ",34))\n'
 # Last byte of a Can source is the newline supplied by Owlet.
 return head+'  p := '+literal(s.payload[:-1])+'\n'+prefix+'  repeat i from 0 to strsize(p) - 1\n    pst.Str(string("=> c "))\n    pst.Dec(byte[p][i])\n    pst.Char(10)\n  pst.Str(string("=> c 10",34,")",10))\n'
wrap={'spin28':emit}
labels={'spin28':['Propeller Spin','Spin string, repeat and terminal subset / CPython WASI']}
payload='abc " line\n'
bad=[head+'  pst.Char(x)\n']
def register(reg):
 reg('spin28','python',['-B','/tools/spire48628e.py'],[
 (head+'  x := 6 * 7\n  pst.Dec(x)\n','42'),
 (head+'  p := string("AB")\n  repeat i from 0 to strsize(p) - 1\n    pst.Dec(byte[p][i])\n','6566'),
 (head+'  p := string("Hallo")\n  pst.Dec(strsize(p))\n','5'),
 (emit(payload),payload)],'github.com/parallaxinc/OpenSpin')

def owl(s):
 import spire48628d
 assert isinstance(s,spire48628d.Program) and s.original.endswith('\n') and s.endswith('=> c 10\n')
 z=spire48628d.Program('(print "'+s[:-1]+'")\n')
 z.payload=s.original
 return z
wrap['owlet']=owl
