def dosato(s):
 assert s.endswith('\n')
 return 'do sayln("'+s[:-1].replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')+'")\n'
wrap={'dosato':dosato}
labels={'dosato':['Dosato','Robotnik08/cdosato']}
def register(reg):
 reg('dosato','cmorsdosato',[],[('make x = 5\ndo sayln(x+3)\n','8\n'),('do sayln(6*7)\n','42\n'),(dosato('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/Robotnik08/cdosato')
