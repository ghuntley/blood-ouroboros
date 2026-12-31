def pile(s):
 assert s.isascii()
 pieces=[]
 for i,p in enumerate(s.split('\\')):
  if i:pieces.append('Slash')
  if p:pieces.append('STDOUT "'+p.replace('"','\\"').replace('\n','\\n').replace('\r','\\r')+'" write')
 return 'proc Slash STDOUT 92 chr write end\n'+' '.join(pieces)
wrap={'pile':pile}
labels={'pile':['Pile (Marcio Dantas)','Scheme procedure evaluator']}
def register(reg):
 reg('pile','qjs',['--std','--script','/tools/schemethirtysix/pile.js'],[
 ('STDOUT 6 7 * tostring write','42'),
 ('proc Square dup * end STDOUT 9 Square tostring write','81'),
 ('4 let n STDOUT n 2 % 0 = if "even" else "odd" end write','even'),
 ('STDOUT "ok" len tostring write','2'),
 (pile('a"b\\c\n'),'a"b\\c\n')],
 'github.com/marc-dantas/pile')
