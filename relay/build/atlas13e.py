import re
def sblx(s):
 assert s and '\0' not in s
 parts=re.findall(rb'[^"\x00-\x1f;\x7f-\xff]+|.',s.encode(),re.S)
 def literal(p):
  if len(p)==1 and (p[0]<32 or p[0]>=127 or p in (b'"',b';')):return str(p[0])
  return '"'+p.decode('ascii')+'"'
 return 'start:\n  '+' '.join(map(literal,parts))+' 0 r sc emit <\nemit:\n  .c p 0 cp ic emit <\n'
wrap={'sblx':sblx}
labels={'sblx':['SBL-X','Independent SBL-X byte-stack VM / QuickJS']}
def register(reg):
 reg('sblx','qjs',['--std','--script','/tools/atlas13e.js'],[
 ('start:\n  7 >d 6 <d * .\n','42'),
 ('start:\n  "Hello, world!" r s _s\n','Hello, world!'),
 ('start:\n  3 sc count <\ncount:\n  p . 1 - p 0 cp ic count <\n','321'),
 ('start:\n  5 8 + p * .\n','169'),
 (sblx('a";b\nc\\d\n'),'a";b\nc\\d\n')],'esolangs.org/w/index.php?title=SBL-X&oldid=112635')
