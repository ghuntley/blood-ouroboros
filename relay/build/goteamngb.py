from goteaml import line
def moxy(s):
 assert '"' not in s
 return 'print("'+line(s)+'")\n'
wrap={'moxy':moxy}
labels={'moxy':['Moxy','Pannagaperumal/moxy']}
def register(reg):
 reg('moxy','goteamngbmoxy',[],[('x := 7\nprint(x*6)','42\n'),(moxy('foo\nbar\n'),'foo\nbar\n')],'github.com/Pannagaperumal/moxy')
def mapl(s):
 from json import dumps
 t=dumps(line(s),ensure_ascii=False)[1:-1]
 t=t.replace(chr(92)+'"',chr(92)+'x22').replace("'",chr(92)+'x27').replace(';',chr(92)+'u003b')
 return "leaf text = '"+t+"'; print text;\n"
