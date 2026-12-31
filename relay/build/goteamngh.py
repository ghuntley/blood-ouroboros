from goteaml import line
def cixac(s):
 t=line(s)
 assert '"' not in t
 return 'print("'+t+'")\n'
wrap={'cixac':cixac}
labels={'cixac':['Cixac','JoshuaHenriques/cixac']}
def register(reg):
 reg('cixac','goteamnghcixac',[],[('for (i, value in [7]) { print(value*6) }\n','42\n'),(cixac('a\nb\n'),'a\nb\n')],'github.com/JoshuaHenriques/cixac')
