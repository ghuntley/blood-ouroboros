D='__INSERT_TABLE__'
def table(d,k):
 return ''.join("printc '"+c+"';" for c in d) if k=='cstarstar06' else d
def cstar(s):
 assert s.isascii()
 return D.join(''.join('printc '+str(ord(c))+';' for c in t) for t in s.split(D))
def imm(c):return '(({<((<'+str(ord(c))+'>)'
def loop(i,s,start='',end=''):
 assert '}' not in s
 return '({<<['+s+'}](<0>)((}<(<1>)(([<'+str(i)+')({<<([<0>](<2>)(]<<(<1>](<2>)(}<'+str(i+1)+']'+''.join(map(imm,start))+'(({<(<2>)'+''.join(map(imm,end))+'((<<'+str(i)+')(([<'+str(i+1)+')'
def brackets(s):
 l,r=s.split(D)
 return loop(1,l)+loop(3,D,"printc '","';")+loop(5,r)
wrap={'brackets06':brackets,'cstarstar06':cstar}
labels={'brackets06':['Brackets','[] register machine with null-terminated data and indirect addressing / QuickJS'],'cstarstar06':['C**','C** integer expressions and structured statements / QuickJS']}
def register(reg):
 reg('brackets06','qjs',['--std','--script','/tools/arc53806a.js'],[
 ('({<<((<60>](<1>)({[<((<5>](<1>)(({<(<1>)','A'),
 ('({<<((<11>](<3>)({}<((<6>](<3>)(({<(<3>)','B'),
 (loop(0,'Hi'),'Hi'),('((<<1)(({<((<65>)(([<1)(({<((<90>)','Z')
 ],'esolangs.org/wiki/Brackets')
 reg('cstarstar06','qjs',['--std','--script','/tools/arc53806cstar.js'],[
 ('x = 6 * 7; print x;','42'),("if 2 > 1 then printc 'A'; end;",'A'),
 ('x = 3; while x > 0 then print x; x = x + -1; end;','321'),
 ("x = 'H'; := 'i'; printc x; printc x[1];",'Hi')
 ],'esolangs.org/wiki/C**')
bad={'brackets06':['(({<((<1>', '((<<3)', '({<<[x}](<99>)'],'cstarstar06':['print x;', 'x = 1 * ;','while 1 then']}
