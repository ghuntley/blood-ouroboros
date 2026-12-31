from goteaml import line
def wyrm(s):
 t=line(s)
 assert t and t.isascii()
 return '= '+repr(t.replace(chr(92),chr(92)*2).replace('{',chr(92)+'{'))+' + ""\n'
wrap={'wyrm':wyrm}
labels={'wyrm':['Wyrm','KathTheDragon/Wyrm']}
def register(reg):
 reg('wyrm','python',['-B','/tools/pymuz25/start.py'],[('= 6 * 7\n','42\n'),('= "hello {3*4}"\n','hello 12\n'),(wyrm('a{b}c\\n"Q\n'),'a{b}c\\n"Q\n')],'github.com/KathTheDragon/Wyrm')
