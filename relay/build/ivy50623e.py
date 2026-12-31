import json
def encode(s):
 D='__INSERT_TABLE__'
 if D not in s:return 'Write '+json.dumps(s)+'\n'
 p,q=s.split(D)
 assert p.isascii() and q.isascii() and '@<' not in s
 lit=chr(96)
 def unwrap(t):
  assert len(t)%8==0
  output=t[3::8]
  assert t==''.join(lit+"'"+lit+x+lit+'/'+lit+'.' for x in output)
  return output
 assert q.endswith('@') and len(p)>=4
 body=unwrap(p[4:])+D+unwrap(q[:-1])
 return 'Write '+json.dumps(p[:4])+'; Each '+json.dumps(body)+' ?x {Write '+json.dumps(lit+"'"+lit)+' x '+json.dumps(lit+'/'+lit+'.')+'}; Write "@"\n'
controls=[('let foo = 3 * 7; Write foo "!"','21!'),('Each "ABC" ?c {Write "<" c ">"}','<A><B><C>'),('let v = 5 + 2; Each "xy" ?s {Write s v}','x7y7'),(encode('a"b\\c\n'),'a"b\\c\n')]
bad='Each "xy" ?n {Write z}'
# registered
wrap={'kogut23':encode}
labels={'kogut23':['kogut','Kogut let bindings, integer expressions, Write and Each subset / CPython WASI']}
def register(reg):reg('kogut23',"python",["-B","/tools/ivy50623e.py"],controls,'kokogut.sourceforge.net/kogut.pdf')
