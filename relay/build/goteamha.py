from goteaml import line
def piton(s):
 t=line(s)
 assert all(k not in t for k in ('"',chr(92)+"n"))
 return 'drukuvaty "'+t.replace(chr(10),chr(92)+"n")+'"\n'
wrap={'piton':piton}
labels={'piton':['Piton (Olexiy Odarchuk)','OlexiyOdarchuk/piton']}
def register(reg):
 reg('piton','goteamhapiton',[],[('x = 7\ndrukuvaty x*6','42\n'),('i = 1\npoky i < 3:\n    drukuvaty i\n    i = i+1\n','1\n2\n'),(piton('hello\n'),'hello\n')],'github.com/OlexiyOdarchuk/piton')
def ratna(s):
 t=line(s)
 assert not any(k in t for k in ['~R3KQ~','~R3KB~','~R3KN~'])
 b=chr(92)
 t=t.replace(b,'~R3KB~').replace('"','~R3KQ~').replace('\n','~R3KN~').replace("'",b+"'").replace('#{',b+'#{')
 return "पाठ = 'पाठ' ल्याउ\nपाठ.साट(पाठ.साट(पाठ.साट('"+t+"','~R3KQ~','#{['x']}'[१]),'~R3KB~','\\\\'),'~R3KN~','\n') भन\n"
