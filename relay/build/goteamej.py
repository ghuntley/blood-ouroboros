from goteaml import line
import re
def dbaseii(s):
 t=line(s)
 parts=re.split(r'(["\x27/])',t)
 commands=['CHR('+str(ord(x))+')' if j%2 else "'"+x+"'" for j,x in enumerate(parts) if x]
 return ';'.join(('? ' if j+1==len(commands) else '?? ')+x for j,x in enumerate(commands))+'\n'
def esstack(s):
 t=line(s)
 assert '"' not in t and '//' not in t and '\n' not in t
 return '"'+t+'" dump\n'
wrap={'esstack':esstack}
labels={'esstack':['Eslang (Esequiel378 stack language)','Esequiel378/eslang']}
def register(reg):
 reg('esstack','goteamejesstack',[],[('6 7 * dump','42\n'),(esstack('abc\n'),'abc\n')],'github.com/Esequiel378/eslang')
