import re
def emit(s):
 assert s.isascii() and '@X@' not in s
 def part(t):
  if re.match(r'[\s"_$.]',t):return f'C.y.{ord(t)} p_c_y'
  return 'S.x.'+t+' p_s_x'
 return 's"x" c"y" '+' '.join(map(part,re.findall(r'[^\s"_$.]+|[\s"_$.]',s.replace('__INSERT_TABLE__','@X@')))).replace('@X@','__INSERT_TABLE__')+' e'
wrap={'xorbb':emit}
labels={'xorbb':['XOR','Brain Boy 53 typed variable and branch interpreter / QuickJS']}
def register(reg):
 reg('xorbb','qjs',['--std','--script','/tools/arc49706b.js'],[
 ('i"x" i"y" I.x.7 I.y.5 x.x.y.y p_i_y','2'),('s"hi" S.hi.Hello p_s_hi','Hello'),('c"x" C.x.67 p_c_x','C'),('i"x" i"y" I.x.1 I.y.0 f$x$x$x$y p_i_y p_i_x','1')
 ],'esolangs.org/wiki/XOR')
bad=[b'I.x.1',b's"x" I.x.3',b'c"x" C.x.130 p_c_x']
