def emit(s):
 assert chr(34) not in s and chr(10) not in s
 return 'Rotina para que se execute o programa:\nDefina "console" como o tipo da aplicação.\n'+'Escreva "'+s+'" para StdOut.\nFeche o programa.\n'

wrap={'portpuro':emit}
labels={'portpuro':['Português Puro','Console entry procedure, integer arithmetic and string concatenation / CPython WASI']}
negative='Rotina para que se execute o programa:\nDefina "console" como o tipo da aplicação.\nEscreva "A" vezes 3 para StdOut.\nFeche o programa.\n'
def register(reg):
 reg('portpuro','python',['-B','/tools/ivy50655b/main.py'],[('Rotina para que se execute o programa:\nDefina "console" como o tipo da aplicação.\nEscreva 6 vezes 7 para StdOut.\nFeche o programa.\n', '42'), ('Rotina para que se execute o programa:\nDefina "console" como o tipo da aplicação.\nEscreva "olá" junto com "!" para StdOut.\nFeche o programa.\n', 'olá!'), ('Rotina para que se execute o programa:\nDefina "console" como o tipo da aplicação.\nEscreva 9 menos 2 para StdOut.\nFeche o programa.\n', '7'), ('Rotina para que se execute o programa:\nDefina "console" como o tipo da aplicação.\nEscreva 21 mais 8 para StdOut.\nFeche o programa.\n', '29')],'rosettacode.org/wiki/Portugu%C3%AAs_Puro')

class Console(str):pass
def display(s):
 p=Console(emit(s));p.expr=s
 return p
def bridge(s):
 from ivy50655f import bridge
 src=bridge(s.expr)
 l,r=s.split(s.expr)
 def lit(t):return 'string.char('+','.join(map(str,t.encode()))+')'
 return src.replace(' gen_text(', ' gen_text('+lit(l)+') gen_text(',1)+' gen_text('+lit(r)+')'
