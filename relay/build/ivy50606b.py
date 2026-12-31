D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
def encode(s):return ''.join("'"+c if 32<=ord(c)<127 else str(ord(c))+'..' for c in s)
def emit(s):
 assert s.isascii()
 return '0 0 o'+D.join(map(encode,s.split(D)))
def bridge(s):
 l,r=s.split(D)
 def q(s):return '"'+s.replace('\\','\\\\').replace('"','\\"')+'"'
 body=q(D)
 for c in alpha:body='(replace '+body+' '+q(c)+' '+q(encode(c))+')'
 return '(print (concat '+q(l)+' (concat '+body+' '+q(r)+')))'
wrap={'contineq':emit}
labels={'contineq':['ContinuousEquation','Continuous x scan, prefix curves and ASCII output / QuickJS']}
def register(reg):
 reg('contineq','qjs',['--std','--script','/tools/ivy50606b.js'],[
 ("0 0 F+x1..\n1 2 o'A\n2 0 o'Z\n3 4 o'B",'AB'),("0 0 o+60..5..*6..11..",'AB'),
 ("0 0 o'K\n1/2 0 o'!","K!"),("1 0 o+64..X","A")
 ],'esolangs.org/wiki/ContinuousEquation')
bad=[b'0 0 oZ',b'0 0 o300..',b'wrong']
