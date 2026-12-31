from goteaml import line
def daad(s):
 assert "'''" not in s
 return "اطبع('''"+line(s)+"''')\n"
wrap={'daad':daad}
labels={'daad':['Daad','daadLang/daad']}
def register(reg):
 reg('daad','goteamatdaad',[],[('اطبع(6*7)','42\n'),(daad('abc\n'),'abc\n')],'github.com/daadLang/daad')
