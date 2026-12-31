from goteaml import line
def pisc(s):
 s=line(s)
 assert '" ' not in s and '"\n' not in s and '"\t' not in s
 return '"'+s+'" priv_puts\n'
def dodo(s):
 out=[]
 for i,x in enumerate(s.encode().decode('latin1').split('"')):
  if i:out.append('34 OUTC DO')
  if x:out.append('"'+x+'" OUTS DO')
 return ' '.join(out)+'\n'
wrap={'pisc':pisc,'dodo':dodo}
labels={'pisc':['PISC','yumaikas/PISC'],'dodo':['DODO','QuantumV2/dodo']}
def register(reg):
 for n,p in [('pisc','6 7 * >string priv_puts'),('dodo','6 7 * DO OUTN DO 10 OUTC DO')]:
  reg(n,'goteamav'+n,[],[(p,'42\n'),(wrap[n]('abc\n'),'abc\n')],'github.com/'+labels[n][1])
