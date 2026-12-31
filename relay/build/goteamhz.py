from goteaml import line
def rootlang(s):
 t=line(s)
 assert chr(92) not in t
 return 'print("'+t.replace('"',chr(92)+'"')+'");\n'
wrap={'rootlang':rootlang}
labels={'rootlang':['Rootlang','andresvie/rootlang']}
def register(reg):
 reg('rootlang','goteamhzrootlang',[],[('let add = (x,y) => {return x+y;};print(add(10,32));','42\n'),('let x=5;print(x);','5\n'),(rootlang('a"b\n'),'a"b\n')],'github.com/andresvie/rootlang')
