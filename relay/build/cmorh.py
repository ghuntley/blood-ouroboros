def nur(s):
 assert s.endswith('\n')
 return 'println("'+s[:-1].replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')+'")\n'
wrap={'nur':nur}
labels={'nur':['Nur','alkhizanah/nur']}
def register(reg):
 reg('nur','cmorhnur',[],[('i = 5\nprintln(i += 4)\n','9\n'),('println(5 < 6)\n','true\n'),('println(len("abcdefghi"))\n','9\n'),('println(7*6)\n','42\n'),(nur('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/alkhizanah/nur')
