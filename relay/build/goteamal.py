from goteaml import line
def autoit(s):
 t=line(s)
 assert t.count("\n")+t.count("'")<10
 t=t.replace("'", """' & "'" & '""").replace("\n","' & @LF & '")
 return "ConsoleWrite('"+t+"' & @LF)\n"
wrap={'autoit':autoit}
labels={'autoit':['AutoIt','JoshuaDoes/autogo']}
def register(reg):
 reg('autoit','goteamalautoit',[],[('ConsoleWrite(6 * 7)\n','42'),(autoit('abc\n'),'abc\n')],'github.com/JoshuaDoes/autogo')
