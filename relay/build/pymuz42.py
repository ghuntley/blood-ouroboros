from goteaml import line
def vsharp(s):
 t=line(s)
 assert t==t.strip() and ' ' not in t and '\n' not in t
 return 'PRINT '+t+'\n'
def velice_tight(s):
 from pymuz33 import velice_compact
 t=line(velice_compact(s))[6:-1]
 marker=next(c for c in 'GHIJKLMNOPQRSTUVWYZ~%|?^@!' if c not in t)
 return 'print(replace('+t.replace(' ',marker)+',chr('+str(ord(marker))+'),chr(32)))\n'
wrap={'vsharp':vsharp}
labels={'vsharp':['V-Sharp','spyssr3/V-sharp-my-programming-language']}
def register(reg):
 reg('vsharp','python',['-B','/tools/pymuz42/start.py'],[("MOV <x> 25\nADD <x> 17\nPRINT <x>\n",'42\n'),("PRINT hello\n",'hello\n'),(vsharp('x\'y\\Z\n'),'x\'y\\Z\n')],'github.com/spyssr3/V-sharp-my-programming-language')
