def moonlet(s):
 assert s.startswith("'") and s.endswith("'\n")
 t=s[1:-2]
 assert not set(t).intersection(chr(34)+chr(39)+chr(92)+"\n\r")
 return "=! '"+t+"'\n"
wrap={'moonlet':moonlet}
labels={'moonlet':['Moonlet','SonicwaveNL/Moonlet']}
def register(reg):
 reg('moonlet','python',['-B','/tools/pymmp53/run.py'],[('=: x 6\n=* x 7\n=! x\n','42\n'),('=: x 9\n=+ x 4\n=! x\n','13\n'),(moonlet("'a b'\n"),"'a b'\n")],'github.com/SonicwaveNL/Moonlet')
def vow(s):
 assert s.endswith('\n')
 t=s[:-1]
 marks=[]
 for c in [96,34,39,10,13,92]:
  if chr(c) in t:
   m='~Mo'+str(c)+'~'
   assert m not in t
   marks.append((m,c))
   t=t.replace(chr(c),m)
 expr='`'+t+'`'
 for m,c in marks:expr='replace('+expr+',`'+m+'`,chr('+str(c)+'))'
 return 'print('+expr+')'
