from goteaml import line
from json import dumps
def vector(s):
 t=line(s)
 assert t.count("'")<100 and not any(x.endswith(chr(92)) for x in t.split("'"))
 return "'"+t.replace("'", """'+"'"+'""")+"'"+"\n"
def xenith(s):
 return "PRINT("+dumps(line(s),ensure_ascii=False)+")\n"
wrap={'pyvector':vector,'xenith':xenith}
labels={'pyvector':['Vector (Ensiss)','Ensiss/vector'],'xenith':['Xenith','jhayonline/xenpy']}
def register(reg):
 reg('pyvector','python',['-B','/tools/pymuz12/vector/start.py'],[('6*7\n','42.0\n'),('"ABC" + "DEF"\n','ABCDEF\n'),(vector("x'y\n"),"x'y\n")],'github.com/Ensiss/vector')
 reg('xenith','python',['-B','/tools/pymuz12/xenith/start.py'],[('spawn x = 6\nPRINT(x * 7)\n','42\n'),('PRINT("abc" + "def")\n','abcdef\n'),(xenith('q"\\\nx\n'),'q"\\\nx\n')],'github.com/jhayonline/xenpy')
