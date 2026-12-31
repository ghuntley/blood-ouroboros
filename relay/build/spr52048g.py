import json
D='__INSERT_TABLE__'
def emit(s):
 terms=[];buf=''
 for c in s:
  if c in '"\n':
   if buf:terms.append('"'+buf+'"');buf=''
   terms.append('['+str(ord(c))+']')
  else:buf+=c
 if buf:terms.append('"'+buf+'"')
 return 'O←'+'∪'.join(terms)
wrap={'msm48':emit}
labels={'msm48':['Multi-Set Manipulator','Ordered byte multisets, membership and algebra subset / qjs']}
def register(reg):
 reg('msm48','qjs',['--std', '--script', '/tools/spr52048g.js'],controls,'esolangs.org/w/index.php?title=Multi-Set_Manipulator&oldid=117705')
controls=[('O←U"banana"', 'ban'), ('O←"abcd"∩"cba"', 'abc'), ('O←("abb"-"b")∪[66,67]', 'aBC'), ('O←"abc"Δ"bcd"', 'ad')]
negative='O←"open'
