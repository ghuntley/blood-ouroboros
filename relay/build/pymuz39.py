from goteaml import line
def verboze(s):
 t=line(s)
 assert '"' not in t and "'" not in t and '\n' not in t
 return "display'"+t+"';\n"
def adz_clean(s):
 import goteamaj
 return goteamaj.adz(s).replace("'",r'\x27')
wrap={'verboze':verboze}
labels={'verboze':['Verboze','Bastien-crg/Verboze']}
def register(reg):
 reg('verboze','python',['-B','/tools/pymuz39/start.py'],[('display(6*7);\n','42\n'),("display'foo'+'bar';\n",'foobar\n'),(verboze('abc\\xyz\n'),'abc\\xyz\n')],'github.com/Bastien-crg/Verboze')
