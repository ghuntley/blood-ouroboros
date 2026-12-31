from collections import Counter
D='__INSERT_TABLE__'
labels={'happle09':['(HA)pple waITING','Named Turing machine with multi-definition and state detection / WASI C']}
class Link(str):pass
def table(s,k='happle09'):
 return s.encode().decode('latin1').translate({i:str(i)+',' for i in range(256)})
start='&load\nload _ '
stop='256 r show\nshow 256 * .halt *\nshow * * .outb *\n$show .outb * * r\n'
def program(s):
 out=Link(start+D.join(map(table,s.split(D)))+stop)
 out.raw=s
 return out
wrap={'happle09':program}
def craft(p):
 from sun56009a import compress,safe
 original=p.raw
 text,pairs=compress(original,safe)
 def gsub(expr,key,rep):
  return '(string gsub ! '+expr+',"'+key+'",'+rep+')'
 expr='"#'+original.start.replace('<','~').replace('\n','@')+text+'@$"'
 for tok,cmd in reversed(pairs):
  expr=gsub(expr,tok,'"'+cmd.replace('<','~')+'"')
 for key,rep in [('~','<'),('@','\n'),('%+','+'),('%-','-'),('%.','.'),('>','>')]:
  expr=gsub(expr,key,'"'+table(rep)+'"')
 def literal(t):
  return '(string char ! '+','.join(map(str,map(ord,t)))+')'
 expr=gsub(expr,'#',literal(start))
 expr=gsub(expr,'%$',literal(stop[:-1]))
 return 'print ! ('+expr+')\n'
tests={'happle09':[('0 _ a w r\nw _ b s l\ns a * .outc *\n$s .outc * .halt *','a'),
 ('&go\ngo _ 65,66,67 n write\nwrite * * .outb *\n$write .outb * .halt *','C'),
 ('0 _ a,b r s\ns a * .outc *\n$s .outc * z r\nz b * .outc *\n$z .outc * .halt *','ab')]}
def register(reg):
 reg('happle09','sun56009b',['happle09'],tests['happle09'],'esolangs.org/w/index.php?title=(HA)pple_waITING&oldid=74436')
